from django.shortcuts import render
from django.http import HttpResponse

def index(request):
    # Render exam_page.html
    return render(request, 'index.html')