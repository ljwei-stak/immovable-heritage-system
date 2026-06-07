from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import HeritageCategory, HeritageRelic, MonitoringRecord, Profile


class HeritageSystemTests(TestCase):
    def setUp(self):
        self.category = HeritageCategory.objects.create(name="古建筑")
        self.relic = HeritageRelic.objects.create(
            code="TEST-001",
            name="测试文物",
            category=self.category,
            protection_level=HeritageRelic.ProtectionLevel.CITY,
            address="测试地点",
        )
        self.user = User.objects.create_user(username="manager", password="manager123")
        self.user.profile.role = Profile.Role.MANAGER
        self.user.profile.save()

    def test_monitoring_record_calculates_warning_level(self):
        record = MonitoringRecord.objects.create(
            relic=self.relic,
            temperature=35,
            humidity=60,
            vibration=1,
        )

        self.assertEqual(record.risk_level, MonitoringRecord.RiskLevel.WARNING)
        self.assertTrue(record.alert_message)

    def test_public_home_is_accessible(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "测试文物")

    def test_dashboard_requires_login_then_loads(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 302)

        self.client.login(username="manager", password="manager123")
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
