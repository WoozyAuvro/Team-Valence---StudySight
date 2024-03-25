from django.shortcuts import render
from django.http import HttpResponse

def statspage(request):
    return HttpResponse("This is statistics page")
