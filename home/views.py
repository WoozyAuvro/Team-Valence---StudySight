from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template import loader
from django.contrib.auth.decorators import login_required
#@login_required(login_url='/user/login')
def homepage(request):
    template = loader.get_template('home.html')
    return render(request, 'home.html')
#@login_required(login_url='/user/login')
def hum(request):
    return redirect('/')