# myapp/views.py
from django.shortcuts import render, redirect
from .models import UploadedImage
from datetime import datetime
from django.conf import settings
import os
from .models import Exam, Question
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from .forms import QuestionForm

def exam_form(request):
    if request.method == 'POST':
        # Extract form data
        subject = request.POST.get('subject')
        edu_level = request.POST.get('edu_level')
        difficulty = request.POST.get('difficulty')
        duration = request.POST.get('duration')
        num_questions = request.POST.get('num_questions')

        # Concatenate all sub-subjects into a single field
        sub_subjects = ', '.join(request.POST.getlist('sub_subject'))

        # Create and save Exam object
        exam = Exam.objects.create(
            subject=subject,
            sub_subject=sub_subjects,
            edu_level=edu_level,
            difficulty=difficulty,
            duration=duration,
            num_questions=num_questions
        )

        # Set session variable to indicate exam submission
        request.session['exam_submitted'] = True

        # Redirect to a success page
        return HttpResponseRedirect('/success/')  # Change the URL as needed

    # If not a POST request, render the exam form template
    return render(request, 'exam_form.html')

def success_page(request):
    # Check if the 'exam_submitted' key exists in the session
    if not request.session.get('exam_submitted'):
        # If not, redirect the user to the exam form page
        messages.error(request, 'Please submit the exam form first.')
        return redirect('exam_form')  # Change 'exam_form' to your exam form URL name

    # Get the latest exam entry from the database
    latest_exam = Exam.objects.latest('id')

    # Pass necessary data to the template
    question_numbers = list(range(1, latest_exam.num_questions + 1))

    context = {
        'subject': latest_exam.subject,
        'sub_subjects': latest_exam.sub_subject.split(', '),
        'difficulty': latest_exam.difficulty,
        'num_questions': latest_exam.num_questions,
        'duration': latest_exam.duration*60, # Convert duration to seconds
        'question_numbers': question_numbers
    }

    # Render the success page template with data
    return render(request, 'exam_success.html', context)

def submit_questions(request):
    if request.method == 'POST':
        # Loop through the submitted form data to save each question along with image file names
        for key, value in request.FILES.items():
            # Get the question number from the key (e.g., question_image_1)
            question_number = int(key.split('_')[-1])
            # Retrieve or create the question object
            question, _ = Question.objects.get_or_create(pk=question_number)
            # Save the uploaded image file name to the question object
            question.answer_images = value
            question.save()
    return HttpResponse("<H1>Your Answers have been submitted</H1>")


def image_upload(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        uploaded_image = UploadedImage.objects.create(image=image)
        uploaded_image.save()
        return redirect('image_upload')

    return render(request, 'image_upload.html')

def upload_images(request):
    if request.method == 'POST':
        form = QuestionForm(request.POST, request.FILES)
        if form.is_valid():
            # Save the question text
            question_text = form.cleaned_data['question_text']
            question = Question.objects.create(question_text=question_text)
            
            # Save the uploaded images
            images = request.FILES.getlist('images')
            for image in images:
                question.answer_images.create(image=image)
            
            return redirect('submit-page')  # Redirect to success page or any other page
    else:
        form = QuestionForm()
    return render(request, 'image_upload.html', {'form': form})

