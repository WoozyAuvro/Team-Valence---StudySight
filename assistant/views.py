from django.shortcuts import render
from django.http import HttpResponse

def assistantpage(request):
    return HttpResponse("This is assistant page")
