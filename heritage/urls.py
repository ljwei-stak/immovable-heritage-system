from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/register/", views.register, name="register"),
    path("relics/", views.relic_list, name="relic_list"),
    path("relics/new/", views.relic_create, name="relic_create"),
    path("relics/<int:pk>/", views.relic_detail, name="relic_detail"),
    path("relics/<int:pk>/edit/", views.relic_update, name="relic_update"),
    path("relics/<int:pk>/delete/", views.relic_delete, name="relic_delete"),
    path("inspections/", views.inspection_list, name="inspection_list"),
    path("inspections/new/", views.inspection_create, name="inspection_create"),
    path("monitoring/", views.monitoring_list, name="monitoring_list"),
    path("monitoring/new/", views.monitoring_create, name="monitoring_create"),
    path("plans/", views.plan_list, name="plan_list"),
    path("plans/new/", views.plan_create, name="plan_create"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/new/", views.project_create, name="project_create"),
    path("users/", views.user_list, name="user_list"),
    path("users/<int:pk>/edit/", views.user_update, name="user_update"),
    path("settings/", views.parameter_list, name="parameter_list"),
    path("logs/", views.log_list, name="log_list"),
]
