# myapp/models.py
from django.db import models

class InputData(models.Model):
    edulevel = models.CharField(max_length=100)
    subject = models.CharField(max_length=100)
    sub_subjects = models.TextField()  # Field to store all sub-subjects as a comma-separated string
