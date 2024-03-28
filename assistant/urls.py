from django.urls import path
from .views import chatbot


urlpatterns = [
    path('assistant/', chatbot, name='assistant')
]