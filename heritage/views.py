import json
from functools import wraps

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import (
    ConservationProjectForm,
    HeritageRelicForm,
    InspectionRecordForm,
    MonitoringRecordForm,
    ProtectionPlanForm,
    RegisterForm,
    SystemParameterForm,
    UserManageForm,
)
from .models import (
    ConservationProject,
    HeritageCategory,
    HeritageRelic,
    InspectionRecord,
    MonitoringRecord,
    OperationLog,
    Profile,
    ProtectionPlan,
    SystemParameter,
)


def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return Profile.Role.ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


def has_any_role(user, roles):
    role = get_role(user)
    return role in roles or user.is_superuser


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if not has_any_role(request.user, roles):
                messages.error(request, "你没有访问该功能的权限。")
                return redirect("dashboard")
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator


def log_operation(request, action, module, obj=""):
    if not request.user.is_authenticated:
        return
    OperationLog.objects.create(
        user=request.user,
        action=action,
        module=module,
        object_repr=str(obj)[:200],
        ip_address=request.META.get("REMOTE_ADDR"),
    )


def home(request):
    relics = HeritageRelic.objects.filter(is_published=True).select_related("category")
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    if query:
        relics = relics.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(address__icontains=query)
            | Q(era__icontains=query)
        )
    if category_id:
        relics = relics.filter(category_id=category_id)
    context = {
        "relics": relics[:12],
        "categories": HeritageCategory.objects.all(),
        "query": query,
        "category_id": category_id,
        "total_relics": HeritageRelic.objects.filter(is_published=True).count(),
        "total_categories": HeritageCategory.objects.count(),
        "warning_count": MonitoringRecord.objects.filter(risk_level__in=["warning", "critical"]).count(),
    }
    return render(request, "heritage/home.html", context)


@login_required
def dashboard(request):
    relics = HeritageRelic.objects.all()
    inspections = InspectionRecord.objects.select_related("relic", "inspector")
    if get_role(request.user) == Profile.Role.INSPECTOR:
        inspections = inspections.filter(inspector=request.user)
    category_data = list(
        relics.values("category__name")
        .annotate(total=Count("id"))
        .order_by("category__name")
    )
    level_data = list(
        relics.values("protection_level")
        .annotate(total=Count("id"))
        .order_by("protection_level")
    )
    risk_data = list(
        MonitoringRecord.objects.values("risk_level")
        .annotate(total=Count("id"))
        .order_by("risk_level")
    )
    context = {
        "stats": {
            "relics": relics.count(),
            "categories": HeritageCategory.objects.count(),
            "inspections": inspections.count(),
            "alerts": MonitoringRecord.objects.filter(risk_level__in=["warning", "critical"]).count(),
            "plans": ProtectionPlan.objects.count(),
            "projects": ConservationProject.objects.count(),
        },
        "recent_relics": relics.select_related("category")[:6],
        "recent_inspections": inspections[:6],
        "recent_alerts": MonitoringRecord.objects.select_related("relic").filter(
            risk_level__in=["warning", "critical"]
        )[:6],
        "category_chart": json.dumps(
            [{"name": item["category__name"] or "未分类", "value": item["total"]} for item in category_data],
            ensure_ascii=False,
        ),
        "level_chart": json.dumps(
            [
                {"name": dict(HeritageRelic.ProtectionLevel.choices).get(item["protection_level"], item["protection_level"]), "value": item["total"]}
                for item in level_data
            ],
            ensure_ascii=False,
        ),
        "risk_chart": json.dumps(
            [
                {"name": dict(MonitoringRecord.RiskLevel.choices).get(item["risk_level"], item["risk_level"]), "value": item["total"]}
                for item in risk_data
            ],
            ensure_ascii=False,
        ),
    }
    return render(request, "heritage/dashboard.html", context)


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "注册成功，已进入系统。")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "heritage/form.html", {"form": form, "title": "用户注册", "submit_text": "注册"})


def relic_list(request):
    relics = HeritageRelic.objects.select_related("category")
    if not has_any_role(request.user, [Profile.Role.ADMIN, Profile.Role.MANAGER]):
        relics = relics.filter(is_published=True)
    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")
    level = request.GET.get("level", "")
    if query:
        relics = relics.filter(
            Q(name__icontains=query)
            | Q(code__icontains=query)
            | Q(address__icontains=query)
            | Q(description__icontains=query)
        )
    if category_id:
        relics = relics.filter(category_id=category_id)
    if level:
        relics = relics.filter(protection_level=level)
    return render(
        request,
        "heritage/relic_list.html",
        {
            "relics": relics,
            "categories": HeritageCategory.objects.all(),
            "levels": HeritageRelic.ProtectionLevel.choices,
            "query": query,
            "category_id": category_id,
            "level": level,
        },
    )


def relic_detail(request, pk):
    relic = get_object_or_404(HeritageRelic.objects.select_related("category"), pk=pk)
    if not relic.is_published and not has_any_role(request.user, [Profile.Role.ADMIN, Profile.Role.MANAGER]):
        messages.error(request, "该文物信息暂未公开。")
        return redirect("relic_list")
    return render(
        request,
        "heritage/relic_detail.html",
        {
            "relic": relic,
            "plans": relic.plans.all()[:5],
            "projects": relic.projects.all()[:5],
            "monitoring_records": relic.monitoring_records.all()[:8],
            "inspections": relic.inspections.all()[:8],
        },
    )


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER)
def relic_create(request):
    if request.method == "POST":
        form = HeritageRelicForm(request.POST, request.FILES)
        if form.is_valid():
            relic = form.save(commit=False)
            relic.created_by = request.user
            relic.save()
            log_operation(request, "新增", "文物信息", relic)
            messages.success(request, "文物信息已新增。")
            return redirect("relic_detail", pk=relic.pk)
    else:
        form = HeritageRelicForm()
    return render(request, "heritage/form.html", {"form": form, "title": "新增文物", "submit_text": "保存"})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER)
def relic_update(request, pk):
    relic = get_object_or_404(HeritageRelic, pk=pk)
    if request.method == "POST":
        form = HeritageRelicForm(request.POST, request.FILES, instance=relic)
        if form.is_valid():
            relic = form.save()
            log_operation(request, "修改", "文物信息", relic)
            messages.success(request, "文物信息已更新。")
            return redirect("relic_detail", pk=relic.pk)
    else:
        form = HeritageRelicForm(instance=relic)
    return render(request, "heritage/form.html", {"form": form, "title": "编辑文物", "submit_text": "保存"})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER)
def relic_delete(request, pk):
    relic = get_object_or_404(HeritageRelic, pk=pk)
    if request.method == "POST":
        log_operation(request, "删除", "文物信息", relic)
        relic.delete()
        messages.success(request, "文物信息已删除。")
        return redirect("relic_list")
    return render(request, "heritage/confirm_delete.html", {"object": relic, "title": "删除文物"})


@login_required
def inspection_list(request):
    inspections = InspectionRecord.objects.select_related("relic", "inspector")
    if get_role(request.user) == Profile.Role.INSPECTOR:
        inspections = inspections.filter(inspector=request.user)
    return render(request, "heritage/inspection_list.html", {"inspections": inspections})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER, Profile.Role.INSPECTOR)
def inspection_create(request):
    if request.method == "POST":
        form = InspectionRecordForm(request.POST, request.FILES)
        if form.is_valid():
            inspection = form.save(commit=False)
            inspection.inspector = request.user
            inspection.save()
            log_operation(request, "新增", "文物巡查", inspection)
            messages.success(request, "巡查记录已提交。")
            return redirect("inspection_list")
    else:
        form = InspectionRecordForm()
    return render(request, "heritage/form.html", {"form": form, "title": "新增巡查记录", "submit_text": "提交"})


@login_required
def monitoring_list(request):
    records = MonitoringRecord.objects.select_related("relic")
    return render(request, "heritage/monitoring_list.html", {"records": records})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER, Profile.Role.INSPECTOR)
def monitoring_create(request):
    if request.method == "POST":
        form = MonitoringRecordForm(request.POST)
        if form.is_valid():
            record = form.save()
            log_operation(request, "新增", "安全监测", record)
            messages.success(request, "监测记录已保存，系统已自动计算风险等级。")
            return redirect("monitoring_list")
    else:
        form = MonitoringRecordForm()
    return render(request, "heritage/form.html", {"form": form, "title": "新增监测记录", "submit_text": "保存"})


@login_required
def plan_list(request):
    plans = ProtectionPlan.objects.select_related("relic")
    return render(request, "heritage/plan_list.html", {"plans": plans})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER)
def plan_create(request):
    if request.method == "POST":
        form = ProtectionPlanForm(request.POST, request.FILES)
        if form.is_valid():
            plan = form.save()
            log_operation(request, "新增", "保护计划", plan)
            messages.success(request, "保护计划已保存。")
            return redirect("plan_list")
    else:
        form = ProtectionPlanForm()
    return render(request, "heritage/form.html", {"form": form, "title": "新增保护计划", "submit_text": "保存"})


@login_required
def project_list(request):
    projects = ConservationProject.objects.select_related("relic")
    return render(request, "heritage/project_list.html", {"projects": projects})


@role_required(Profile.Role.ADMIN, Profile.Role.MANAGER)
def project_create(request):
    if request.method == "POST":
        form = ConservationProjectForm(request.POST, request.FILES)
        if form.is_valid():
            project = form.save()
            log_operation(request, "新增", "保护工程", project)
            messages.success(request, "保护工程已保存。")
            return redirect("project_list")
    else:
        form = ConservationProjectForm()
    return render(request, "heritage/form.html", {"form": form, "title": "新增保护工程", "submit_text": "保存"})


@role_required(Profile.Role.ADMIN)
def user_list(request):
    query = request.GET.get("q", "").strip()
    users = User.objects.select_related("profile").order_by("username")
    if query:
        users = users.filter(Q(username__icontains=query) | Q(first_name__icontains=query) | Q(email__icontains=query))
    return render(request, "heritage/user_list.html", {"users": users, "query": query})


@role_required(Profile.Role.ADMIN)
def user_update(request, pk):
    user = get_object_or_404(User.objects.select_related("profile"), pk=pk)
    if request.method == "POST":
        form = UserManageForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            log_operation(request, "修改", "用户管理", user.username)
            messages.success(request, "用户信息已更新。")
            return redirect("user_list")
    else:
        form = UserManageForm(instance=user)
    return render(request, "heritage/form.html", {"form": form, "title": f"编辑用户：{user.username}", "submit_text": "保存"})


@role_required(Profile.Role.ADMIN)
def parameter_list(request):
    if request.method == "POST":
        form = SystemParameterForm(request.POST)
        if form.is_valid():
            parameter = form.save()
            log_operation(request, "新增", "系统设置", parameter)
            messages.success(request, "系统参数已保存。")
            return redirect("parameter_list")
    else:
        form = SystemParameterForm()
    return render(request, "heritage/parameter_list.html", {"parameters": SystemParameter.objects.all(), "form": form})


@role_required(Profile.Role.ADMIN)
def log_list(request):
    logs = OperationLog.objects.select_related("user")[:120]
    return render(request, "heritage/log_list.html", {"logs": logs})
