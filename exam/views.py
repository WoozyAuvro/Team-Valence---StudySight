# myapp/views.py
from django.shortcuts import render, redirect
from .models import UploadedImage, Image
from datetime import datetime
from django.conf import settings
import os
from .models import Exam, Question, ImageData, exam_stats, results
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .AI import NpromptQA, promptQA, GenerateQuestions, jsonContent, here

def get_file_creation_time(file_path):
    """Function to get the creation time of a file."""
    return os.path.getmtime(file_path)

def get_last_n_images(folder_path, n):
    """Function to return the last N images sorted by creation time."""
    # Get list of all file names in the directory
    file_names = os.listdir(folder_path)

    # Create a list of tuples containing (file_name, creation_time)
    file_info = [(file_name, get_file_creation_time(os.path.join(folder_path, file_name))) for file_name in file_names]

    # Sort the list based on creation time
    sorted_files = sorted(file_info, key=lambda x: x[1], reverse=True)

    # Extract file names from sorted list
    last_n_images = [file_info[0] for file_info in sorted_files[:n]]

    return last_n_images

def evaluate(request):
    user = request.user  # Get the current authenticated user
    es = len(exam_stats.objects.all().values())
    questions = Question.objects.filter(exam_serial=es).values()

    n = 0
    for qs in questions:
        imgqs = ImageData.objects.filter(value__contains=str(n+1), exam_serial=es).values()
        n=n+1
        list = [None]*len(imgqs)
        cor = True
        conclusion = "-"
        details = "-"
        topic = ""
        i = 0
        for x in imgqs:
            list[i] = "/media/images/" + x["image"]
            i=i+1
        qt = qs["question_text"]
        ans = NpromptQA(list, f"This is a question: {qt};\n And the provided image(s) contain the answer to question number {n}. Evaluate answer to the question number {n}. Only evaluate Answer to the Question {n}, skip any other answers if available.\n And please take your time and be careful, do not make a mistake.\n Be as much precise as possible.\n And, say 1 for correct answer, say 0 for incorrect answer, also say 0 for answers that you can't determine. Only return 1 or 0, don't say anything else.", 100, 0.1)
        #ans = NpromptQA(list, f"This is a question: {qt};\n Evaluate answer to the question number {n}. Only evaluate Answer to the Question {n}, skip any other answers if available.\n And please take your time and be careful, do not make a mistake.\n Be as much precise as possible.", 100, 0.1)
        ans2 = jsonContent(ans.content)
        print(ans2)
        if ("0" in str(ans2)):
            cor = False
        else:
            cor = True
        if (cor == False):
            cs1 = NpromptQA(list, f"This is a question: {qt}; And the provided image(s) contain the answer to question number {n}. Explain what is wrong about the answer to the question number {n} in 3 lines. And, please take your time but do it carefully.", 300, 0.5)
            conclusion = jsonContent(cs1.content)
        if (cor == False):
            cs2 = NpromptQA(list, f"This is a question: {qt}; And the provided image(s) contain the answer to question number {n}. Explain what is wrong about the answer to the question number {n} in 100 words. And, please take your time but do it carefully.", 1000, 0.8)
            details = jsonContent(cs2.content)
        topic1 = NpromptQA(list, f"This is a question: {qt}; What is the topic of this question? Just say the topic. Don't say anything else.", 100, 0.3)
        topic = jsonContent(topic1.content)
        results.objects.create(
            user=user,  # Associate the result with the current user
            exam_serial=es,
            question_text=qt,
            correct=cor,
            conclusion=conclusion,
            details=details,
            qs_topic=topic
        )
    return redirect("/stats")
    return HttpResponse("<H1>Your answer script has been evaluated. Go to Statistics page to see it.</H1>")

def save_values(request):
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith('value_'):
                image_index = int(key.split('_')[1])
                image_filename = request.POST.get(f'image_{image_index}')
                image_data = ImageData(exam_serial = len(exam_stats.objects.all().values()) + 1,image=image_filename, value=value)
                image_data.save()
        stats = exam_stats.objects.create()
        stats.save()
        return redirect("/stats")
        return HttpResponse("<H1>Success!</H1>")
    return HttpResponse("<H1>Error</H1>")


def image_list(request):
    images = os.listdir('media/images')
    return render(request, 'image_list.html', {'images': images})

def upload_images(request):
    if request.method == 'POST':
        #title = request.POST.get('title')
        images = request.FILES.getlist('images')  # Get list of uploaded files

        for image in images:
            # Create a new Image object for each uploaded file and save it
            Image.objects.create(title="", image_file=image)

        return redirect('upload_success')
    else:
        return render(request, 'upload_images.html')

def upload_success(request):
    return render(request, 'upload_success.html')

@login_required(login_url='/user/login')
def exam_form(request):
    if request.method == 'POST':
        # Extract form data
        subject = request.POST.get('subject')
        edu_level = request.POST.get('edu_level')
        difficulty = request.POST.get('difficulty')
        duration = request.POST.get('duration')
        num_questions = request.POST.get('num_questions')
        typeqs = request.POST.get('typeqs')
        language = request.POST.get('language')

        exam_serial = len(exam_stats.objects.all().values()) + 1

        # Concatenate all sub-subjects into a single field
        sub_subjects = ', '.join(request.POST.getlist('sub_subject'))

        # Create and save Exam object
        exam = Exam.objects.create(
            subject=subject,
            sub_subject=sub_subjects,
            edu_level=edu_level,
            difficulty=difficulty,
            duration=duration,
            num_questions=num_questions,
            typeqs=typeqs,
            language=language,
            exam_serial=exam_serial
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
    questions = GenerateQuestions(latest_exam.subject, latest_exam.sub_subject, latest_exam.difficulty, latest_exam.edu_level, latest_exam.num_questions, latest_exam.language, latest_exam.typeqs)

    for qs in questions:
        Question.objects.create(
            exam_serial=len(exam_stats.objects.all().values()) + 1,
            question_text=qs
        )

    context = {
        'subject': latest_exam.subject,
        'sub_subjects': latest_exam.sub_subject.split(', '),
        'difficulty': latest_exam.difficulty,
        'num_questions': latest_exam.num_questions,
        'duration': latest_exam.duration*60, # Convert duration to seconds
        'questions': questions
    }

    # Render the success page template with data
    return render(request, 'exam_success.html', context)

def submit_questions(request):
    if request.method == 'POST':
        # Loop through the submitted form data to save each question along with image file names
        images = request.FILES.getlist('images')  # Get list of uploaded files
        N=0
        for image in images:
            # Create a new Image object for each uploaded file and save it
            Image.objects.create(image_file=image)
            N=N+1

        last_n_images = get_last_n_images('media/images', N)
        return render(request, 'image_list.html', {'images': last_n_images})
    return HttpResponse("<H1>Error</H1>")


def image_upload(request):
    if request.method == 'POST':
        image = request.FILES.get('image')
        uploaded_image = UploadedImage.objects.create(image=image)
        uploaded_image.save()
        return redirect('image_upload')

    return render(request, 'image_upload.html')
"""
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

"""