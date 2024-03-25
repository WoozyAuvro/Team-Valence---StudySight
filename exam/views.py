from django.shortcuts import render
from django.http import HttpResponse

def exampage(request):
    return HttpResponse("This is exam page")
