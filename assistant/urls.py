from django.urls import path
from .views import assistantpage


urlpatterns = [
    path('assistant/', assistantpage)
]