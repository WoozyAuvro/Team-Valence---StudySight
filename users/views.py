from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .models import CustomUser
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            return redirect('home') 
        else:
             # Replace 'home' with the name of your home page URL pattern
            return render(request, 'login.html', {"err":"enter correct credintials"})
    return render(request, 'login.html')
def register(request):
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

def userCheck(request):
    pass
    #CustomUser.check_password(raw_password=pas)
    return render(request, 'register.html')
    #make a view function to check the database if the user credentials ar valid or not