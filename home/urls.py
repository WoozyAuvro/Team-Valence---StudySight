from django.urls import path
from .views import homepage, hum


urlpatterns = [
    path('', homepage, name='home'),
    path('home/', hum, name='homie'),
]