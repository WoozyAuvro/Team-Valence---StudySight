from django.shortcuts import render
from django.http import HttpResponse
from .sector import Sector
from exam.models import Exam, exam_stats, ImageData, Question, results
from exam.views import forceQuitHandler



def getSector(serial):
    ls = Question.objects.filter(exam_serial=serial).values()
    table_data = [None]*len(ls)
    result = results.objects.filter(exam_serial=serial).values()
    i = 0
    marks = 0
    examobj = Exam.objects.filter(exam_serial=serial).values()[0]
    for q in ls:
        r = result[i]
        i =  i+1
        imgqs = ImageData.objects.filter(value__contains=str(i), exam_serial=serial).values()
        
        list = [None]*len(imgqs)
        n = 0
        for x in imgqs:
            list[n] = "http://localhost:8000/media/images/" + x["image"]
            n=n+1
        marks = marks + int(r["score"])
        table_data[i-1] = Sector.TableData(q["question_text"], r["score"], r["conclusion"], r["details"], r["qs_topic"], list)
    marks = marks/len(ls)
    exam_s = exam_stats.objects.all()[serial-1]
    return Sector(exam_s.datetime.strftime('%d-%m-%Y %H:%M:%S'), str(serial), marks, examobj["subject"] , examobj["sub_subject"], table_data)


def statspage(request):
    #forceQuitHandler()
    es_latest = len(exam_stats.objects.all().values())
    sectors = []
    for i in range(es_latest - 1, -1, -1):
        s = getSector(i+1)
        sectors.append(s)

    context = {
        "sectors": sectors
    }
    # Render the success page template with data
    return render(request, 'stats.html', context)
