from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import (
    ConservationProject,
    HeritageRelic,
    InspectionRecord,
    MonitoringRecord,
    Profile,
    ProtectionPlan,
    SystemParameter,
)


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                widget.attrs.setdefault("class", "checkbox")
            elif isinstance(widget, forms.FileInput):
                widget.attrs.setdefault("class", "file-input")
            else:
                widget.attrs.setdefault("class", "input")


class RegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(label="邮箱", required=False)
    phone = forms.CharField(label="联系方式", max_length=30, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email", "phone")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data.get("email", "")
        if commit:
            user.save()
            user.profile.phone = self.cleaned_data.get("phone", "")
            user.profile.role = Profile.Role.PUBLIC
            user.profile.save()
        return user


class HeritageRelicForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = HeritageRelic
        fields = [
            "code",
            "name",
            "category",
            "protection_level",
            "era",
            "address",
            "latitude",
            "longitude",
            "description",
            "historical_background",
            "image",
            "video",
            "audio",
            "document",
            "status",
            "is_published",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "historical_background": forms.Textarea(attrs={"rows": 4}),
        }


class InspectionRecordForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = InspectionRecord
        fields = [
            "relic",
            "checked_at",
            "appearance",
            "environment",
            "issue_found",
            "issue_description",
            "photo",
            "status",
        ]
        widgets = {
            "checked_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "appearance": forms.Textarea(attrs={"rows": 3}),
            "environment": forms.Textarea(attrs={"rows": 3}),
            "issue_description": forms.Textarea(attrs={"rows": 3}),
        }


class MonitoringRecordForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = MonitoringRecord
        fields = ["relic", "temperature", "humidity", "vibration", "recorded_at", "remark"]
        widgets = {
            "recorded_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "remark": forms.Textarea(attrs={"rows": 3}),
        }


class ProtectionPlanForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ProtectionPlan
        fields = [
            "relic",
            "title",
            "goal",
            "measures",
            "start_date",
            "end_date",
            "responsible_person",
            "attachment",
            "status",
        ]
        widgets = {
            "goal": forms.Textarea(attrs={"rows": 3}),
            "measures": forms.Textarea(attrs={"rows": 4}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class ConservationProjectForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ConservationProject
        fields = [
            "relic",
            "name",
            "content",
            "contractor",
            "start_date",
            "end_date",
            "progress",
            "status",
            "attachment",
        ]
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4}),
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class SystemParameterForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = SystemParameter
        fields = ["key", "value", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class UserManageForm(StyledFormMixin, forms.ModelForm):
    role = forms.ChoiceField(label="角色", choices=Profile.Role.choices)
    phone = forms.CharField(label="联系方式", max_length=30, required=False)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "is_active", "is_staff"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        profile = getattr(self.instance, "profile", None)
        if profile:
            self.fields["role"].initial = profile.role
            self.fields["phone"].initial = profile.phone

    def save(self, commit=True):
        user = super().save(commit=commit)
        profile, _ = Profile.objects.get_or_create(user=user)
        profile.role = self.cleaned_data["role"]
        profile.phone = self.cleaned_data.get("phone", "")
        if commit:
            profile.save()
        return user
