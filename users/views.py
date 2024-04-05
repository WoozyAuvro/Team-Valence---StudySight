from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib.auth import logout as user_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from .forms import UserRegistrationForm
from exam.models import results as Results
from exam.models import Exam
import json
from django.db.models import Avg
from .forms import PDFDocumentForm
from .pdf import send, embed_text, sql_insert, pdf_extraction


def logout(request):
    user_logout(request)
    messages.error(request, "user logged out")
    return redirect('/user/login')

@login_required(login_url='/user/login')
def profile(request):
    user = request.user
    exam_results = {}
    
    # Query the Exam model to get the subjects associated with each exam taken by the user
    exams = Exam.objects.filter(user=user)
    subjects = [exam.subject for exam in exams]

    # Query the Results model to get the scores associated with each exam taken by the user
    results = Results.objects.filter(user=user)
    scores = [result.score for result in results]
    avg_score = results.aggregate(Avg('score'))['score__avg']
    try:
        avgScore = round(avg_score, 2)
    # Pass the subjects and scores separately to the template
        return render(request, "profile.html", {"subjects": json.dumps(subjects), "scores": json.dumps(scores), "avg": avgScore})
    except:
        return render(request, "profile.html", {"subjects": json.dumps(subjects), "scores": json.dumps(scores), "avg": avg_score})
    
from django.urls import reverse

@login_required(login_url='/user/login')
def upload_pdf(request):
    if request.method == 'POST':
        form = PDFDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_user = form.save(commit=False)
            pdf_user.user = request.user
            pdf_user.save()
            pdf_name = pdf_user.pdf_file.name
            send(patha=pdf_name)
            messages.success(request, "PDF uploaded. You can check it out in Assistant and Exam Form")
            return redirect('/user/profile')
    else:
        form = PDFDocumentForm()
    return render(request, 'profile.html', {'form': form})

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
