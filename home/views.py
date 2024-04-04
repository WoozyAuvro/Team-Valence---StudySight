from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template import loader
from django.contrib.auth.decorators import login_required
#@login_required(login_url='/user/login')
def homepage(request):
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    is_android = 'Android' in user_agent

    if is_android:
        return render(request, 'andro-home.html')
    else:
        return render(request, 'home.html')
#@login_required(login_url='/user/login')
def hum(request):
    return redirect('/')