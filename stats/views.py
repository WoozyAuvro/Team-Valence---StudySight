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
        imgqs = ImageData.objects.filter(value__contains=str(i+1), exam_serial=serial, user=user).values()
        
        img_urls = []
        for img_data in imgqs:
            img_url = request.build_absolute_uri('/media/images/') + img_data["image"]
            img_urls.append(img_url)
        
        marks += int(r["score"])
        table_data[i] = Sector.TableData(q["question_text"], r["score"], r["conclusion"], r["details"], r["qs_topic"], img_urls)
        i += 1
        
    marks /= len(ls)
    marks = round(marks, 2)
    exam_s = exam_stats.objects.filter(user=user).all()[serial-1]
    if not examobj["book_name"] == "":
        book_message = "Context Book: " + examobj["book_name"]
    else:
        book_message = ""
    return Sector(exam_s.datetime.strftime('%d-%m-%Y %H:%M:%S'), str(serial), marks, examobj["subject"], examobj["sub_subject"], table_data, examobj["edu_level"], examobj["book"], book_message)

@login_required(login_url='/user/login')
def statspage(request):
    user = request.user
    es_latest = len(exam_stats.objects.filter(user=user).all().values())
    sectors = []
    for i in range(es_latest, 0, -1):
        s = getSector(user=user, serial=i, request=request)
        if s is not None:
            sectors.append(s)

    context = {
        "sectors": sectors
    }
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    is_android = 'Android' in user_agent
    if is_android:
    # Render the success page template with data
        return render(request, 'stats.html', context)
    else:
        return render(request, 'stats-m.html', context)
