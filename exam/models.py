# myapp/models.py
from django.db import models
from django.contrib.auth.models import User

class Exam(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=User.objects.first)
    subject = models.CharField(max_length=100)
    sub_subject = models.CharField(max_length=100)
    edu_level = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=10, choices=[('Easy', 'Easy'), ('Medium', 'Medium'), ('Hard', 'Hard')])
    duration = models.IntegerField(choices=[(5, '5 mins'), (10, '10 mins'), (15, '15 mins'), (20, '20 mins'), (30, '30 mins')])
    num_questions = models.IntegerField()
    typeqs = models.CharField(default='Random', max_length=100)
    language = models.CharField(default='English', max_length=100)
    exam_serial = models.IntegerField(default=1)
    instruction = models.TextField(default="Nothing")
    book = models.BooleanField(default="False")
    limit = models.IntegerField(default=3)
    book_name = models.TextField(default = "")

class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=User.objects.first)
    exam_serial = models.IntegerField(default=1)
    question_text = models.TextField()

# myapp/models.py
class Image(models.Model):
    image_file = models.ImageField(upload_to='images/')

class ImageData(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=User.objects.first)
    exam_serial = models.IntegerField(default=1)
    image = models.ImageField(upload_to='images/')
    value = models.CharField(max_length=100)

class exam_stats(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=User.objects.first)
    datetime = models.DateTimeField(auto_now=True)

class results(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=User.objects.first)
    exam_serial = models.IntegerField(default=1)
    question_text = models.TextField()
    score = models.IntegerField(default=100)
    conclusion = models.TextField()
    details = models.TextField()
    qs_topic = models.CharField(max_length=100)
