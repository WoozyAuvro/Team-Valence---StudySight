from django.contrib.auth.hashers import make_password, check_password
from django.db import models
from django.contrib.auth.models import User

class PDFDocument(models.Model):
    pdf_file = models.FileField(upload_to='pdfs/')
    user = models.ForeignKey(User, on_delete=models.CASCADE, default=None)
    file_code = models.CharField(max_length=100, default = "")

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super(PDFDocument, self).__init__(*args, **kwargs)
        if user:
            self.user = user

    def __str__(self):
        return self.pdf_file.name

class ProgressTracker(models.Model):
    percentage = models.FloatField(default=0)  # Field to store the progress percentage

    def __str__(self):
        return f"Progress: {self.percentage}%"