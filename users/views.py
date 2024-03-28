from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser
from .forms import UserRegistrationForm

def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            return redirect('home') 
        else:
             # Replace 'home' with the name of your home page URL pattern
            messages.success(request, 'invalid credintials')
            return redirect('login')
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

def registerOLD(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            dt = CustomUser(email=email, username=username, password=password)
            CustomUser.save(dt)
            return render(request, 'register.html', {"log":"successfully registered! go to login page"})
        except:
            #return redirect('../login/', {"err":"user already exists. please log in"})
            return render(request, 'register.html', {"err":"user already exists. please sign in to your account"})
        
    return render(request, 'register.html')