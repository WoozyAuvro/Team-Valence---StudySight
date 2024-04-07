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
import json, threading
from django.http import JsonResponse
from .models import ProgressTracker, PDFDocument
from django.db.models import Avg
from .forms import PDFDocumentForm
from .pdf import send
import random


def logout(request):
    user_logout(request)
    messages.error(request, "user logged out")
    return redirect('/user/login')

@login_required(login_url='/user/login')
def profile(request):
    user = request.user
    exam_results = {}
    
    exams = Exam.objects.filter(user=user)
    sub = []
    subjects = [exam.subject for exam in exams]

    results = Results.objects.filter(user=user)
    scores = [result.score for result in results]
    avg_score = results.aggregate(Avg('score'))['score__avg']

    books = PDFDocument.objects.filter(user=user)
    booklist = []
    for bk in books:
        booklist.append(bk.pdf_file.name.replace("pdfs/", ""))
    
    try:
        avgScore = round(avg_score, 2)
    
        return render(request, "profile.html", {"subjects": json.dumps(subjects), "scores": json.dumps(scores), "avg": avgScore, "booklist":booklist})
    except:
        return render(request, "profile.html", {"subjects": json.dumps(subjects), "scores": json.dumps(scores), "avg": avg_score, "booklist":booklist})
    
from django.urls import reverse

@login_required(login_url='/user/login')
def upload_pdf(request):
    if request.method == 'POST':
        form = PDFDocumentForm(request.POST, request.FILES)
        if form.is_valid():
            pdf_user = form.save(commit=False)
            pdf_user.user = request.user
            pdf_user.save()
            random_string = str(random.randint(1, 100000))
            random_string = "T" + random_string
            pdf_user.file_code = random_string
            pdf_user.save()
            pdf_name = pdf_user.pdf_file.name
            # Start a new thread for sending the PDF
            thread = threading.Thread(target=send, kwargs={'patha': pdf_name, 'table': random_string})
            thread.start()
            
            messages.success(request, "PDF is being uploaded. You can check it out in Assistant and Exam Form")
            return redirect('/user/profile')
    else:
        form = PDFDocumentForm()
    return render(request, 'profile.html', {'form': form})

def progress_data(request):
    progress_tracker = ProgressTracker.objects.last()
    progress_percentage = progress_tracker.percentage if progress_tracker else 0
    return JsonResponse({'progress': progress_percentage})

def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('/user/profile') 
        else:
            messages.error(request, 'Invalid credentials')
            return redirect(reverse('login'))  
    return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "succesfully registered!")
            return redirect('login')  
    else:
        form = UserRegistrationForm()
    return render(request, 'register.html', {'form': form})  
