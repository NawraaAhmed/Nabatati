# from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup),
    path('plants/', views.plant_list),
    path('plants/<int:plant_id>/', views.plant_detail),
    path('plants/<int:plant_id>/add/', views.add_user_plant),
    path('my-plants/', views.my_plants),
    path('my-plants/<int:user_plant_id>/', views.user_plant_detail),
    path('my-plants/<int:user_plant_id>/delete/', views.delete_user_plant),
    path('my-plants/<int:user_plant_id>/edit/', views.edit_user_plant),
    path('my-plants/<int:user_plant_id>/care-logs/add/', views.add_care_log),
    path('my-plants/<int:user_plant_id>/calendar/', views.toggle_care_log),
    path('care-logs/<int:care_log_id>/edit/', views.edit_care_log),
    path('care-logs/<int:care_log_id>/delete/', views.delete_care_log),
    path('plant-requests/', views.plant_requests),
    path('plant-requests/new/', views.add_plant_request),
    path('plant-requests/<int:plant_request_id>/edit/', views.edit_plant_request),
    path('plant-requests/<int:plant_request_id>/delete/', views.delete_plant_request),
]
