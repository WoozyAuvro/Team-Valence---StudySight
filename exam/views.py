# myapp/views.py
from django.shortcuts import render, redirect
from .models import Image
from datetime import datetime
from django.conf import settings
import os
from .models import Exam, Question, ImageData, exam_stats, results
from django.http import HttpResponseRedirect, HttpResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .AI import NpromptQA, GenerateQuestionsBook, GenerateQuestions, jsonContent, gpt4Query, phul_context
from users.pdf import querie_here
from django.http import HttpResponseBadRequest
from users.models import PDFDocument

def forceQuitHandler(user):
    es = len(exam_stats.objects.filter(user=user).values())
    exams_to_delete = Exam.objects.filter(exam_serial__gt=es, user=user)
    exams_to_delete.delete()
    qs_to_delete = Question.objects.filter(exam_serial__gt=es, user=user)
    qs_to_delete.delete()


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
    es = len(exam_stats.objects.filter(user=user).all().values())
    questions = Question.objects.filter(exam_serial=es, user=user).values()
    eobj = Exam.objects.filter(exam_serial=es, user=user).values()[0]
    n = 0
    for qs in questions:
        imgqs = ImageData.objects.filter(value__contains=str(n+1), exam_serial=es, user=user).values()
        n=n+1
        list = [None]*len(imgqs)
        conclusion = "-"
        details = "-"
        topic = eobj["sub_subject"]
        grade = eobj["edu_level"]
        language = eobj["language"]

        if "English" in language or "english" in language:
            langnote = ""
            langnote2 = ""
        else:
            langnote = f"Note: Output must be in {language}. And speak in {language} as if you are a native {language} speaker. Don't use weird language."
            langnote2 = f"Note: The answer may contain {language} text, so first try to understand it properly."
        i = 0
        qt = qs["question_text"]
        if len(imgqs) == 0:
            score = "0"
            conclusion = "The answer image is missing. But I'll provide the answer in the details column."
            details = gpt4Query(f"You're a {grade} level teacher", f"This is a question from {topic}, made for {grade} students: {qt};\n Explain the answer to the question in 70-100 words. The student is of {grade} level, so consider it when you explain the answer. And, please take your time but do it carefully.\n{langnote}")
            
            results.objects.create(
            user=user,  # Associate the result with the current user
            exam_serial=es,
            question_text=qt,
            score=int(score),
            conclusion=conclusion,
            details=details,
            qs_topic=topic
        )
            continue
    
        for x in imgqs:
            list[i] = "/media/images/" + x["image"]
            i=i+1
        
        ans = NpromptQA(list, f"This is a question from {topic}, made for {grade} students: {qt}\n And the provided image(s) contain the answer to question number {n}. Here are some instructions for you:\n1. Evaluate answer to the question number {n} based on answer's quality and its compatibility with {grade} level.\n2. Only evaluate Answer to the Question {n}, skip any other answers if available.\n3. And please take your time and be careful, do not make a mistake.\n4. Try to be the most accurate.\n5. And, give a score between 0 to 100. Say 100 for correct answer, say 0 for incorrect or absent answer, and say something from 1-100 for partially correct answers.\n6. If the Question reqires descriptive answer instead of a decisive direct answer, then give a score between 1-100 based on answer's quality and its compatibility with {grade} level.\n7. But if the answer to the Question is decisive and can be labeled as Correct/Incorrect, say either 100 (for correct) and 0 (for incorrect/absent).\n8. Only return a number from 0 to 100 depending on the answer's quality, accuracy, and its alignment with {grade} level, don't say anything else at all.\n9. The student is of {grade} level, so consider it alongside answer's quality.\n{langnote2}\n Follow the instructions given to the best of your ability.", 100, 0.1)
        #ans = NpromptQA(list, f"This is a question: {qt};\n Evaluate answer to the question number {n}. Only evaluate Answer to the Question {n}, skip any other answers if available.\n And please take your time and be careful, do not make a mistake.\n Be as much precise as possible.", 100, 0.1)
        ans2 = jsonContent(ans.content)
        score = str(ans2)
        
        if ("100" not in score):
            if ("0" == score):
                cs1 = NpromptQA(list, f"This is a question from {topic}, made for {grade} students: {qt};\n And the provided image(s) contain the answer to question number {n}. Give a brief description of 20-30 words regarding what is wrong about the answer to the question number {n}. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\n{langnote}", 1000, 0.5)
                conclusion = jsonContent(cs1.content)
                cs2 = NpromptQA(list, f"This is a question from {topic}, made for {grade} students : {qt};\n And the provided image(s) contain the answer to question number {n}. Give a description of 70-100 words regarding what is wrong about the answer to the question number {n}. Then answer the question yourself. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\n{langnote}", 1000, 0.8)
                details = jsonContent(cs2.content)
            else:
                cs1 = NpromptQA(list, f"This is a question from {topic}, made for {grade} students: {qt};\n And the provided image(s) contain the answer to question number {n}. Give a brief description of 20-30 words regarding what is right and what is wrong about the answer to the question number {n}, and where the student can improve. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\n{langnote}", 1000, 0.5)
                conclusion = jsonContent(cs1.content)
                cs2 = NpromptQA(list, f"This is a question from {topic}, made for {grade} students: {qt};\n And the provided image(s) contain the answer to question number {n}. Give a description of 70-100 words regarding what is right and what is wrong about the answer to the question number {n}, and where the student can improve. Then answer the question yourself. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully. \n{langnote}", 1000, 0.8)
                details = jsonContent(cs2.content)
        else:
            cs1 = NpromptQA(list, f"This is a question from {topic}, made for {grade} students: {qt};\n And the provided image(s) contain the answer to question number {n}. Give a brief description of 20-30 words regarding what is good about the answer to the question number {n} and why you liked the answer. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time. \n{langnote}", 1000, 0.5)
            conclusion = jsonContent(cs1.content)
        
        results.objects.create(
            user=user,  # Associate the result with the current user
            exam_serial=es,
            question_text=qt,
            score=int(score),
            conclusion=conclusion,
            details=details,
            qs_topic=topic
        )
    return redirect("/stats/")

def evaluateBook(request):
    user = request.user  # Get the current authenticated user
    es = len(exam_stats.objects.filter(user=user).all().values())
    questions = Question.objects.filter(exam_serial=es, user=user).values()
    eobj = Exam.objects.filter(exam_serial=es, user=user).values()[0]
    n = 0
    for qs in questions:
        imgqs = ImageData.objects.filter(value__contains=str(n+1), exam_serial=es, user=user).values()
        n=n+1
        list = [None]*len(imgqs)
        conclusion = "-"
        details = "-"
        topic = eobj["sub_subject"]
        grade = eobj["edu_level"]
        language = eobj["language"]

        if "English" in language or "english" in language:
            langnote = ""
            langnote2 = ""
        else:
            langnote = f"Note: Output must be in {language}. And speak in {language} as if you are a native {language} speaker. Don't use weird language."
            langnote2 = f"Note: The answer may contain {language} text, so first try to understand it properly."
        i = 0
        qt = qs["question_text"]
        #context = querie_here(f"{topic}")
        if len(imgqs) == 0:
            score = "0"
            conclusion = "The answer image is missing. But I'll provide the answer in the details column."
            details = gpt4Query(f"You're a {grade} level teacher, specialized in {topic}", f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching the following topics- {topic}, made for {grade} students:\n {qt};\n Explain the answer to the question in 70-100 words based on the provided context as well as your intellect. The student is of {grade} level, so consider it when you explain the answer. And, please take your time but do it carefully.\n{langnote}")
            
            results.objects.create(
            user=user,  # Associate the result with the current user
            exam_serial=es,
            question_text=qt,
            score=int(score),
            conclusion=conclusion,
            details=details,
            qs_topic=topic
        )
            continue
    
        for x in imgqs:
            list[i] = "/media/images/" + x["image"]
            i=i+1
        
        ans = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt}\n And the provided image(s) contain the answer to question number {n}. Here are some instructions for you:\n1.Utilizing the provided context, evaluate answer to the question number {n} based on answer's quality and its compatibility with {grade} level.\n2. Only evaluate Answer to the Question {n}, skip any other answers if available.\n3. And please take your time and be careful, do not make a mistake.\n4. Try to be the most accurate.\n5. And, give a score between 0 to 100. Say 100 for correct answer, say 0 for incorrect or absent answer, and say something from 1-100 for partially correct answers.\n6. If the Question reqires descriptive answer instead of a decisive direct answer, then give a score between 1-100 based on answer's quality and its compatibility with {grade} level.\n7. But if the answer to the Question is decisive and can be labeled as Correct/Incorrect, say either 100 (for correct) and 0 (for incorrect/absent).\n8. Only return a number from 0 to 100 depending on the answer's quality, accuracy, and its alignment with {grade} level, don't say anything else at all.\n9. The student is of {grade} level, so consider it alongside answer's quality.\n10. Must use the provided context during evaluation process.\n{langnote2}\n Follow the instructions given to the best of your ability.", 100, 0.1)
        #ans = NpromptQA(list, f"This is a question: {qt};\n Evaluate answer to the question number {n}. Only evaluate Answer to the Question {n}, skip any other answers if available.\n And please take your time and be careful, do not make a mistake.\n Be as much precise as possible.", 100, 0.1)
        ans2 = jsonContent(ans.content)
        score = str(ans2)
        
        if ("100" not in score):
            if ("0" == score):
                cs1 = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt};\n And the provided image(s) contain the answer to question number {n}. Utilizing the provided context, give a brief description of 20-30 words regarding what is wrong about the answer to the question number {n}. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\nNote: Must use the provided context during evaluation process.\n{langnote}", 1000, 0.5)
                conclusion = jsonContent(cs1.content)
                cs2 = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt};\n And the provided image(s) contain the answer to question number {n}. Utilizing the provided context, give a description of 70-100 words regarding what is wrong about the answer to the question number {n}. Then answer the question yourself. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\nNote: Must use the provided context during evaluation process.\n{langnote}", 1000, 0.8)
                details = jsonContent(cs2.content)
            else:
                cs1 = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt};\n And the provided image(s) contain the answer to question number {n}. Utilizing the provided context, give a brief description of 20-30 words regarding what is right and what is wrong about the answer to the question number {n}, and where the student can improve. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully.\nNote: Must use the provided context during evaluation process.\n{langnote}", 1000, 0.5)
                conclusion = jsonContent(cs1.content)
                cs2 = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt};\n And the provided image(s) contain the answer to question number {n}. Utilizing the provided context, give a description of 70-100 words regarding what is right and what is wrong about the answer to the question number {n}, and where the student can improve. Then answer the question yourself. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time but do it carefully. \nNote: Must use the provided context during evaluation process.\n{langnote}", 1000, 0.8)
                details = jsonContent(cs2.content)
        else:
            cs1 = NpromptQA(list, f"Here is some context for you:\n{phul_context}\n\nThis is a question from the provided context, matching with the following topics- {topic}, made for {grade} students:\n {qt};\n And the provided image(s) contain the answer to question number {n}. Utilizing the provided context, give a brief description of 20-30 words regarding what is good about the answer to the question number {n} and why you liked the answer. Only consider Answer to the Question {n}, skip any other answers if available. The student is of {grade} level, so consider it alongside answer's quality. And, please take your time. \nNote: Must use the provided context during evaluation process.\n{langnote}", 1000, 0.5)
            conclusion = jsonContent(cs1.content)
        
        results.objects.create(
            user=user,  # Associate the result with the current user
            exam_serial=es,
            question_text=qt,
            score=int(score),
            conclusion=conclusion,
            details=details,
            qs_topic=topic
        )
    return redirect("/stats/")

@login_required(login_url='/user/login')
def save_values(request):
    user = request.user
    if request.method == 'POST':
        for key, value in request.POST.items():
            if key.startswith('value_'):
                image_index = int(key.split('_')[1])
                image_filename = request.POST.get(f'image_{image_index}')
                image_data = ImageData(exam_serial = len(exam_stats.objects.filter(user=user).all().values()) + 1,image=image_filename, value=value, user=user)
                image_data.save()
        stats = exam_stats.objects.create(user=user)
        stats.save()
        exam = Exam.objects.filter(user=user, exam_serial=len(exam_stats.objects.filter(user=user).values()))[0]
        if exam.book:
            return redirect('evaluate_book')
        else:
            return redirect('evaluate')
    return HttpResponse("<H1>Error. Go to <a href=\"/home/\">Home</a></H1>")


@login_required(login_url='/user/login')
def exam_form(request):
    user = request.user
    book_names = PDFDocument.objects.filter(user=user)
    booklist = []
    for bk in book_names:
        booklist.append(bk.pdf_file.name.replace("pdfs/", ""))
    forceQuitHandler(user)
    return render(request, 'exam_form.html', {"booklist":booklist})

def success_page(request):
    user = request.user
    # Check if the 'exam_submitted' key exists in the session
    if request.method == 'POST':
        # Extract form data
        subject = request.POST.get('subject')
        edu_level = request.POST.get('edu_level')
        difficulty = request.POST.get('difficulty')
        duration = request.POST.get('duration')
        num_questions = request.POST.get('num_questions')
        typeqs = request.POST.get('typeqs')
        language = request.POST.get('language')
        instruction = request.POST.get('instruction')
        book = request.POST.get('book')
        limit = request.POST.get('limit')
        book_name = request.POST.get('booklist')

        pdf_doc = PDFDocument.objects.filter(user=user, pdf_file__contains=book_name)[0]
        file_code = pdf_doc.file_code
        isBook = False
        if "True" in book:
            isBook = True

        exam_serial = len(exam_stats.objects.filter(user=user).all().values()) + 1

        # Concatenate all sub-subjects into a single field
        sub_subjects = ', '.join(request.POST.getlist('sub_subject'))
        if str(limit) == "":
	        limit = "1"
	    # Create and save Exam object
        exam = Exam.objects.create(
            user=user,
            subject=subject,
            sub_subject=sub_subjects,
            edu_level=edu_level,
            difficulty=difficulty,
            duration=duration,
            num_questions=num_questions,
            typeqs=typeqs,
            language=language,
            exam_serial=exam_serial,
            instruction=instruction,
            book=isBook,
            limit=int(limit),
            book_name=book_name
        )

        latest_exam = Exam.objects.latest('id')

        if latest_exam.book:
            questions = GenerateQuestionsBook(latest_exam.subject, latest_exam.sub_subject, latest_exam.difficulty, latest_exam.edu_level, latest_exam.num_questions, latest_exam.language, latest_exam.typeqs, latest_exam.instruction, int(latest_exam.limit), file_code)
        else:
            questions = GenerateQuestions(latest_exam.subject, latest_exam.sub_subject, latest_exam.difficulty, latest_exam.edu_level, latest_exam.num_questions, latest_exam.language, latest_exam.typeqs, latest_exam.instruction)
        for qs in questions:
         Question.objects.create(
             user = user,
              exam_serial=len(exam_stats.objects.filter(user=user).all().values()) + 1,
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

        return render(request, 'exam_success.html', context)
    else:
        return HttpResponse("<H1>Error. Go to <a href=\"/home/\">Home</a></H1>")

def submit_questions(request):
    user = request.user
    if request.method == 'POST':
        # Loop through the submitted form data to save each question along with image file names
        images = request.FILES.getlist('images')  # Get list of uploaded files
        if len(images) == 0:
            stats = exam_stats.objects.create(user=user)
            stats.save()
            return redirect("evaluate")
        N=0
        for image in images:
            # Create a new Image object for each uploaded file and save it
            Image.objects.create(image_file=image)
            N=N+1

        last_n_images = get_last_n_images('media/images', N)
        latest_exam = Exam.objects.latest('id')
        latest_questions = Question.objects.filter(exam_serial=latest_exam.exam_serial, user=user)
        qs_array=[]
        for y in latest_questions:
            qs_array.append(y.question_text)

        return render(request, 'image_list.html', {'images': last_n_images, 'max_number': qs_array})
    return HttpResponse("<H1>Error. Go to <a href = \"/home/\">Home</a></H1>")

"""
def submit_questions(request):
    user = request.user
    if request.method == 'GET':
        # Loop through the submitted form data to save each question along with image file names
        
        images = request.FILES.getlist('images')  # Get list of uploaded files
        
        if len(images) == 0:
            stats = exam_stats.objects.create(user=user)
            stats.save()
            return redirect("evaluate")
        N=0
        for image in images:
            # Create a new Image object for each uploaded file and save it
            Image.objects.create(image_file=image)
            N=N+1
        N=8
        last_n_images = get_last_n_images('media/images', N)
        latest_exam = Exam.objects.latest('id')
        latest_questions = Question.objects.filter(exam_serial=latest_exam.exam_serial, user=user)
        qs_array=[]
        for y in latest_questions:
            qs_array.append(y.question_text)
        qs_array.append("3. Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! Hello! ")
        return render(request, 'image_list.html', {'images': last_n_images, 'max_number': qs_array})
    return HttpResponse("<H1>Error. Go to <a href = \"/home/\">Home</a></H1>")"""
