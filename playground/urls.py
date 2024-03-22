from django.urls import path
from . import views


urlpatterns = [
    path('home/', views.hello),
    path('page/', views.index),
    path('', views.hello2),
]