from django.contrib import admin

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


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "phone")
    list_filter = ("role",)
    search_fields = ("user__username", "phone")


@admin.register(HeritageRelic)
class HeritageRelicAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "category", "protection_level", "status", "is_published")
    list_filter = ("category", "protection_level", "status", "is_published")
    search_fields = ("code", "name", "address", "era")


admin.site.register(HeritageCategory)
admin.site.register(ProtectionPlan)
admin.site.register(ConservationProject)
admin.site.register(MonitoringRecord)
admin.site.register(InspectionRecord)
admin.site.register(SystemParameter)
admin.site.register(OperationLog)
