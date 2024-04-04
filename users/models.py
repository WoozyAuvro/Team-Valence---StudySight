from django.contrib.auth.hashers import make_password, check_password
from django.db import models

class UploadedPDF(models.Model):
    #fida create models 
    pass
    #pdf_file = models.FileField(upload_to='pdf_files/')
    #pdf_content = models.TextField(blank=True)
    #uploaded_at = models.DateTimeField(auto_now_add=True)