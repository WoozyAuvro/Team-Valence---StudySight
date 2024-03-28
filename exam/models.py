# myapp/models.py
from django.db import models

class Exam(models.Model):
    subject = models.CharField(max_length=100)
    sub_subject = models.CharField(max_length=100)
    edu_level = models.CharField(max_length=100)
    difficulty = models.CharField(max_length=10, choices=[('Easy', 'Easy'), ('Medium', 'Medium'), ('Hard', 'Hard')])
    duration = models.IntegerField(choices=[(5, '5 mins'), (10, '10 mins'), (15, '15 mins'), (20, '20 mins'), (30, '30 mins')])
    num_questions = models.IntegerField()

class UploadedImage(models.Model):
    image = models.ImageField(upload_to='uploads/')


class Question(models.Model):
    question_text = models.TextField()
    answer_images = models.ImageField(upload_to='answers/', blank=True, null=True)

# myapp/models.py

