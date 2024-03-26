from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .forms import UserLoginForm, UserRegistrationForm
from .models import CustomUser

def login(request):
    if request.method == 'POST':
        form = UserLoginForm(request, request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('home')  # Replace 'home' with the name of your home page URL pattern
    else:
        form = UserLoginForm()
    return render(request, 'login.html', {'form': form})


#def register(request):
#    if request.method == 'POST':
#        form = UserRegistrationForm(request.POST)
#        if form.is_valid():
#            username=request.POST.get('username')
#            password=request.POST.get('email')
#            email=request.POST.get('email')
#            print(username, email, password)
#            # Create a new CustomUser instance with the form data
#            new_user = CustomUser(
#                username=form.cleaned_data['username'],
#                email=form.cleaned_data['email'],
#                password=form.cleaned_data['password']  # Note: You should hash the password before saving
#            )
#            new_user.save()  # Save the new user to the database
#            return redirect('login')  # Redirect to login page after successful registration
#    else:
#        form = UserRegistrationForm()
#    return render(request, 'register.html', {'form': form})
#
def register(request):
    if request.method == 'POST':
        print('post')
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            print('valid')
        else:
            print('novalid')
        return render(request, 'register.html')
    else:
        return render(request, '') 