from django.shortcuts import render
from django.http import HttpResponse

def index(response):
    return render(response, 'index.html')

def hello(request):
    return HttpResponse("Hello, gotcha!")

def hello2():
    pass
# Create your views here.
