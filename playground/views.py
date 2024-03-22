from django.shortcuts import render
from django.http import HttpResponse


def hello(request):
    return HttpResponse("Hello, gotcha!")

def hello2():
    pass

def index(request):
    # Render exam_page.html
    return render(request, 'index.html')