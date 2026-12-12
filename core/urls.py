from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('project/<slug:slug>/', views.project_detail, name='project_detail'),
    path('contact/', views.contact, name='contact'),
    # API endpoints for Interactive Project Metrics & Live Feature Playground
    path('api/projects/', views.projects_list_api, name='projects_list_api'),
    path('api/projects/<int:project_id>/metrics/', views.project_metrics_api, name='project_metrics_api'),
    path('api/projects/<int:project_id>/simulate/', views.project_simulate_api, name='project_simulate_api'),
]