from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone


class Profile(models.Model):
    class Role(models.TextChoices):
        ADMIN = "admin", "系统管理员"
        MANAGER = "manager", "文物管理员"
        INSPECTOR = "inspector", "文物巡查员"
        PUBLIC = "public", "普通用户"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.PUBLIC)
    phone = models.CharField("联系方式", max_length=30, blank=True)
    avatar = models.FileField("头像", upload_to="avatars/", blank=True)

    class Meta:
        verbose_name = "用户档案"
        verbose_name_plural = "用户档案"

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"


@receiver(post_save, sender=User)
def ensure_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)


class HeritageCategory(models.Model):
    name = models.CharField("文物类别", max_length=80, unique=True)
    description = models.TextField("说明", blank=True)

    class Meta:
        verbose_name = "文物类别"
        verbose_name_plural = "文物类别"
        ordering = ["name"]

    def __str__(self):
        return self.name


class HeritageRelic(models.Model):
    class ProtectionLevel(models.TextChoices):
        NATIONAL = "national", "全国重点文物保护单位"
        PROVINCIAL = "provincial", "省级文物保护单位"
        CITY = "city", "市级文物保护单位"
        COUNTY = "county", "县级文物保护单位"
        GENERAL = "general", "一般不可移动文物"

    class Status(models.TextChoices):
        NORMAL = "normal", "保存良好"
        WATCH = "watch", "重点关注"
        DANGER = "danger", "存在险情"
        REPAIRING = "repairing", "保护修缮中"

    code = models.CharField("文物编号", max_length=80, unique=True)
    name = models.CharField("文物名称", max_length=120)
    category = models.ForeignKey(
        HeritageCategory,
        verbose_name="文物类别",
        on_delete=models.PROTECT,
        related_name="relics",
    )
    protection_level = models.CharField(
        "保护级别",
        max_length=20,
        choices=ProtectionLevel.choices,
        default=ProtectionLevel.GENERAL,
    )
    era = models.CharField("年代", max_length=80, blank=True)
    address = models.CharField("地点", max_length=240)
    latitude = models.DecimalField("纬度", max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField("经度", max_digits=9, decimal_places=6, null=True, blank=True)
    description = models.TextField("文物介绍", blank=True)
    historical_background = models.TextField("历史背景", blank=True)
    image = models.FileField("图片", upload_to="relic/images/", blank=True)
    video = models.FileField("视频", upload_to="relic/videos/", blank=True)
    audio = models.FileField("音频", upload_to="relic/audios/", blank=True)
    document = models.FileField("文档", upload_to="relic/docs/", blank=True)
    status = models.CharField("保护状态", max_length=20, choices=Status.choices, default=Status.NORMAL)
    is_published = models.BooleanField("公开展示", default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="创建人",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_relics",
    )
    created_at = models.DateTimeField("创建时间", auto_now_add=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "文物信息"
        verbose_name_plural = "文物信息"
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} {self.name}"


class ProtectionPlan(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "草案"
        ACTIVE = "active", "执行中"
        DONE = "done", "已完成"
        PAUSED = "paused", "暂停"

    relic = models.ForeignKey(HeritageRelic, verbose_name="文物", on_delete=models.CASCADE, related_name="plans")
    title = models.CharField("计划名称", max_length=160)
    goal = models.TextField("保护目标")
    measures = models.TextField("保护措施")
    start_date = models.DateField("开始日期", null=True, blank=True)
    end_date = models.DateField("结束日期", null=True, blank=True)
    responsible_person = models.CharField("责任人", max_length=80, blank=True)
    attachment = models.FileField("计划附件", upload_to="plans/", blank=True)
    status = models.CharField("状态", max_length=20, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "保护计划"
        verbose_name_plural = "保护计划"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class ConservationProject(models.Model):
    class Status(models.TextChoices):
        PREPARING = "preparing", "准备中"
        RUNNING = "running", "施工中"
        CHECKING = "checking", "验收中"
        DONE = "done", "已完成"

    relic = models.ForeignKey(HeritageRelic, verbose_name="文物", on_delete=models.CASCADE, related_name="projects")
    name = models.CharField("工程名称", max_length=160)
    content = models.TextField("工程内容")
    contractor = models.CharField("施工单位", max_length=120, blank=True)
    start_date = models.DateField("开工日期", null=True, blank=True)
    end_date = models.DateField("完工日期", null=True, blank=True)
    progress = models.PositiveSmallIntegerField("工程进度", default=0)
    status = models.CharField("状态", max_length=20, choices=Status.choices, default=Status.PREPARING)
    attachment = models.FileField("工程资料", upload_to="projects/", blank=True)
    created_at = models.DateTimeField("创建时间", auto_now_add=True)

    class Meta:
        verbose_name = "保护工程"
        verbose_name_plural = "保护工程"
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class MonitoringRecord(models.Model):
    class RiskLevel(models.TextChoices):
        NORMAL = "normal", "正常"
        WARNING = "warning", "预警"
        CRITICAL = "critical", "严重"

    relic = models.ForeignKey(HeritageRelic, verbose_name="文物", on_delete=models.CASCADE, related_name="monitoring_records")
    temperature = models.DecimalField("温度", max_digits=5, decimal_places=2, null=True, blank=True)
    humidity = models.DecimalField("湿度", max_digits=5, decimal_places=2, null=True, blank=True)
    vibration = models.DecimalField("震动", max_digits=5, decimal_places=2, null=True, blank=True)
    risk_level = models.CharField("风险等级", max_length=20, choices=RiskLevel.choices, default=RiskLevel.NORMAL)
    alert_message = models.CharField("预警信息", max_length=240, blank=True)
    recorded_at = models.DateTimeField("记录时间", default=timezone.now)
    remark = models.TextField("备注", blank=True)

    class Meta:
        verbose_name = "安全监测"
        verbose_name_plural = "安全监测"
        ordering = ["-recorded_at"]

    def __str__(self):
        return f"{self.relic.name} {self.get_risk_level_display()}"

    def save(self, *args, **kwargs):
        self.risk_level = self.calculate_risk_level()
        if self.risk_level != self.RiskLevel.NORMAL and not self.alert_message:
            self.alert_message = "监测数据超出安全阈值，请安排巡查或保护处置。"
        super().save(*args, **kwargs)

    def calculate_risk_level(self):
        temp = float(self.temperature or 0)
        humidity = float(self.humidity or 0)
        vibration = float(self.vibration or 0)
        if temp >= 40 or humidity >= 90 or vibration >= 8:
            return self.RiskLevel.CRITICAL
        if temp >= 32 or humidity >= 78 or vibration >= 4:
            return self.RiskLevel.WARNING
        return self.RiskLevel.NORMAL


class InspectionRecord(models.Model):
    class Status(models.TextChoices):
        NORMAL = "normal", "正常"
        ISSUE = "issue", "发现问题"
        FOLLOWING = "following", "跟进中"
        CLOSED = "closed", "已闭环"

    relic = models.ForeignKey(HeritageRelic, verbose_name="文物", on_delete=models.CASCADE, related_name="inspections")
    inspector = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="巡查员", on_delete=models.SET_NULL, null=True)
    checked_at = models.DateTimeField("巡查时间", default=timezone.now)
    appearance = models.TextField("文物外观")
    environment = models.TextField("周边环境")
    issue_found = models.BooleanField("是否发现问题", default=False)
    issue_description = models.TextField("问题描述", blank=True)
    photo = models.FileField("巡查照片", upload_to="inspection/photos/", blank=True)
    status = models.CharField("处理状态", max_length=20, choices=Status.choices, default=Status.NORMAL)

    class Meta:
        verbose_name = "文物巡查"
        verbose_name_plural = "文物巡查"
        ordering = ["-checked_at"]

    def __str__(self):
        return f"{self.relic.name} {self.checked_at:%Y-%m-%d}"


class SystemParameter(models.Model):
    key = models.CharField("参数键", max_length=80, unique=True)
    value = models.CharField("参数值", max_length=240)
    description = models.TextField("说明", blank=True)
    updated_at = models.DateTimeField("更新时间", auto_now=True)

    class Meta:
        verbose_name = "系统参数"
        verbose_name_plural = "系统参数"
        ordering = ["key"]

    def __str__(self):
        return self.key


class OperationLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="用户", on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField("操作", max_length=80)
    module = models.CharField("模块", max_length=80)
    object_repr = models.CharField("对象", max_length=200, blank=True)
    ip_address = models.GenericIPAddressField("IP 地址", null=True, blank=True)
    created_at = models.DateTimeField("操作时间", auto_now_add=True)

    class Meta:
        verbose_name = "操作日志"
        verbose_name_plural = "操作日志"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user} {self.action} {self.module}"
