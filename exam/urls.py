from django.urls import path
from .views import exampage


urlpatterns = [
    path('exam/', exampage, name='input_form')
]