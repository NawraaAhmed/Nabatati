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
]
