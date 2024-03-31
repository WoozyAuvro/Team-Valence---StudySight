from django.shortcuts import render
from django.http import HttpRequest, request
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .sector import Sector
from exam.models import Exam, exam_stats, ImageData, Question, results
from exam.views import forceQuitHandler

def getSector(user, serial, request):
    ls = Question.objects.filter(exam_serial=serial, user=user).values()
    table_data = [None]*len(ls)
    result = results.objects.filter(exam_serial=serial, user=user).values()
    i = 0
    marks = 0
    try:
        examobj = Exam.objects.filter(exam_serial=serial, user=user).values()[0]
    except:
        return None
    for q in ls:
        r = result[i]
        i =  i+1
        imgqs = ImageData.objects.filter(value__contains=str(i), exam_serial=serial, user=user).values()
        
        list = [None]*len(imgqs)
        n = 0
        for x in imgqs:
            list[n] = request.build_absolute_uri(f'/media/images/"{x["image"]}'.replace('"', ''))
            n=n+1
        marks = marks + int(r["score"])
        table_data[i-1] = Sector.TableData(q["question_text"], r["score"], r["conclusion"], r["details"], r["qs_topic"], list)
    marks = marks/len(ls)
    exam_s = exam_stats.objects.filter(user=user).all()[serial-1]
    return Sector(exam_s.datetime.strftime('%d-%m-%Y %H:%M:%S'), str(serial), marks, examobj["subject"] , examobj["sub_subject"], table_data)

@login_required(login_url='/user/login')
def statspage(request):
    user = request.user
    es_latest = len(exam_stats.objects.filter(user=user).all().values())
    sectors = []
    for i in range(es_latest, 0, -1):
        s = getSector(user=user, serial=(i+1), request=request)
        if s is not None:
            sectors.append(s)

    context = {
        "sectors": sectors
    }
    # Render the success page template with data
    return render(request, 'stats.html', context)
