from django.shortcuts import render
from django.http import HttpResponse


def hello(request):
    return HttpResponse("Hello, gotcha!")

def hello2():
    pass
# Create your views here.
