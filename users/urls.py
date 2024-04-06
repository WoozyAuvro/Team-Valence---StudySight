from django.urls import path
from . import views


urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('', views.logout, name='logout'),
    path('upload/', views.upload_pdf, name='upload_pdf'),
    path('progress_data/', views.progress_data, name='progress_data'),
    #path('get-progress/', views.get_progress, name='get_progress'),
]