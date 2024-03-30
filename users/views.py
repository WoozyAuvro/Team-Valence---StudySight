from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout as user_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .forms import UserRegistrationForm
from exam.models import results as Results

def logout(request):
    user_logout(request)
    messages.error(request, "user logged out")
    return redirect('/user/login')

@login_required(login_url='/user/login')
def profile(request):
    user_results = Results.objects.filter(user=request.user)
    # Pass the exam results to the template
    user_id = User.objects.get(username=request.user)
    return render(request, "profile.html", {"user_results": user_results, "id":user_id})
    return render(request, "profile.html")

from django.urls import reverse

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/user/profile')  # Redirect to profile page after successful login
        else:
            messages.error(request, 'Invalid credentials')
            return redirect(reverse('login'))  # Redirect back to login page
    return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "succesfully registered!")
            # Redirect to login page after successful registration
            return redirect('login')  
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})  
