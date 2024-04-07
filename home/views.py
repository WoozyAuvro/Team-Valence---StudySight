from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template import loader
from django.contrib.auth.decorators import login_required
from exam.views import forceQuitHandler
#@login_required(login_url='/user/login')
def homepage(request):
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    is_android = 'Android' in user_agent
    user = request.user
    if is_android:
        #forceQuitHandler(user)
        return render(request, 'andro-home.html')
    else:
        #forceQuitHandler(user)
        return render(request, 'home.html')
#@login_required(login_url='/user/login')
def hum(request):
    return redirect('/')