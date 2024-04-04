from django.contrib.auth.hashers import make_password, check_password
from django.db import models

class PDFDocument(models.Model):
    pdf_file = models.FileField(upload_to='pdfs/')

    def __str__(self):
        return self.pdf_file.name