from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from heritage.models import (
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


class Command(BaseCommand):
    help = "Create demo users and sample immovable heritage data."

    def handle(self, *args, **options):
        admin = self._user("admin", "admin123", "系统", "管理员", Profile.Role.ADMIN, True, True)
        manager = self._user("manager", "manager123", "文物", "管理员", Profile.Role.MANAGER, True, False)
        inspector = self._user("inspector", "inspector123", "文物", "巡查员", Profile.Role.INSPECTOR, False, False)
        self._user("visitor", "visitor123", "普通", "用户", Profile.Role.PUBLIC, False, False)

        categories = {
            name: HeritageCategory.objects.get_or_create(name=name, defaults={"description": description})[0]
            for name, description in {
                "古建筑": "具有历史、艺术或科学价值的古代建筑和建筑群。",
                "古遗址": "古代人类活动遗留下来的地点和遗存。",
                "石窟寺": "依山开凿或以石窟形式存在的宗教文化遗存。",
                "近现代重要史迹": "近现代历史事件和人物活动相关的不可移动文物。",
            }.items()
        }

        relic_a = self._relic(
            code="WW-440100-001",
            name="南粤古城墙遗址",
            category=categories["古遗址"],
            protection_level=HeritageRelic.ProtectionLevel.PROVINCIAL,
            era="明代",
            address="广东省广州市越秀区",
            latitude="23.129163",
            longitude="113.264435",
            status=HeritageRelic.Status.WATCH,
            created_by=manager,
            description="现存城墙遗址保留了地方城市防御体系的历史信息，是研究岭南城市格局的重要实物资料。",
            historical_background="该遗址与明清时期广州城市建设密切相关，具有较高历史研究价值。",
        )
        relic_b = self._relic(
            code="WW-440100-002",
            name="清代宗祠建筑群",
            category=categories["古建筑"],
            protection_level=HeritageRelic.ProtectionLevel.CITY,
            era="清代",
            address="广东省广州市番禺区",
            latitude="22.937184",
            longitude="113.384129",
            status=HeritageRelic.Status.NORMAL,
            created_by=manager,
            description="建筑群由门楼、前厅、中厅、后寝组成，保存较完整。",
            historical_background="反映了岭南宗族文化、建筑装饰和地方民俗传统。",
        )
        relic_c = self._relic(
            code="WW-440100-003",
            name="近代铁路旧址",
            category=categories["近现代重要史迹"],
            protection_level=HeritageRelic.ProtectionLevel.COUNTY,
            era="近现代",
            address="广东省广州市荔湾区",
            latitude="23.110109",
            longitude="113.244585",
            status=HeritageRelic.Status.REPAIRING,
            created_by=manager,
            description="遗存包含站台基础、轨道残段和配套建筑。",
            historical_background="见证了近代城市交通发展和工业化进程。",
        )

        ProtectionPlan.objects.get_or_create(
            relic=relic_a,
            title="城墙遗址年度保护计划",
            defaults={
                "goal": "控制墙体风化，完善周边排水，提升日常巡查频率。",
                "measures": "进行裂缝记录、植被清理、防水排水检查和游客动线优化。",
                "start_date": date.today(),
                "end_date": date.today() + timedelta(days=180),
                "responsible_person": "文保科",
                "status": ProtectionPlan.Status.ACTIVE,
            },
        )
        ConservationProject.objects.get_or_create(
            relic=relic_c,
            name="铁路旧址保护修缮工程",
            defaults={
                "content": "对站台基础进行加固，修复局部墙体并补充说明牌。",
                "contractor": "岭南文保工程有限公司",
                "start_date": date.today() - timedelta(days=30),
                "end_date": date.today() + timedelta(days=90),
                "progress": 42,
                "status": ConservationProject.Status.RUNNING,
            },
        )
        MonitoringRecord.objects.get_or_create(
            relic=relic_a,
            recorded_at=timezone.now() - timedelta(hours=2),
            defaults={"temperature": 34, "humidity": 82, "vibration": 2.5, "remark": "雨后湿度偏高。"},
        )
        MonitoringRecord.objects.get_or_create(
            relic=relic_b,
            recorded_at=timezone.now() - timedelta(hours=3),
            defaults={"temperature": 28, "humidity": 66, "vibration": 1.2, "remark": "状态稳定。"},
        )
        InspectionRecord.objects.get_or_create(
            relic=relic_a,
            inspector=inspector,
            checked_at=timezone.now() - timedelta(days=1),
            defaults={
                "appearance": "墙体局部有轻微风化。",
                "environment": "周边排水沟有落叶堆积。",
                "issue_found": True,
                "issue_description": "建议安排清理排水沟并复查墙体裂缝。",
                "status": InspectionRecord.Status.FOLLOWING,
            },
        )
        InspectionRecord.objects.get_or_create(
            relic=relic_b,
            inspector=inspector,
            checked_at=timezone.now() - timedelta(days=2),
            defaults={
                "appearance": "主体结构稳定。",
                "environment": "周边环境整洁。",
                "issue_found": False,
                "status": InspectionRecord.Status.NORMAL,
            },
        )

        for key, value, description in [
            ("temperature_warning", "32", "温度预警阈值"),
            ("humidity_warning", "78", "湿度预警阈值"),
            ("vibration_warning", "4", "震动预警阈值"),
            ("backup_period", "7 days", "建议数据备份周期"),
        ]:
            SystemParameter.objects.get_or_create(key=key, defaults={"value": value, "description": description})

        OperationLog.objects.get_or_create(user=admin, action="初始化", module="演示数据", object_repr="seed_demo")
        self.stdout.write(self.style.SUCCESS("Demo data created."))

    def _user(self, username, password, first_name, last_name, role, is_staff, is_superuser):
        user, _ = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        user.set_password(password)
        user.save()
        user.profile.role = role
        user.profile.phone = "13800000000"
        user.profile.save()
        return user

    def _relic(self, **kwargs):
        code = kwargs.pop("code")
        relic, _ = HeritageRelic.objects.get_or_create(code=code, defaults=kwargs)
        for key, value in kwargs.items():
            setattr(relic, key, value)
        relic.code = code
        relic.save()
        return relic

