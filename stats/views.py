from django.shortcuts import render
from django.http import HttpResponse

def statspage(request):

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
