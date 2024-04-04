from django.urls import path
from . import views


urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('', views.logout, name='logout'),
    path('upload/', views.upload_pdf, name='upload_pdf')
]