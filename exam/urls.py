from django.urls import path
from .views import image_upload, exam_form, success_page, submit_questions, upload_images


urlpatterns = [
    path('exam/', exam_form, name='exam_form'),
    path('img/', upload_images, name='image_upload'),
    path('success/', success_page, name='success_page'),
    path('submit-url/', submit_questions, name='submit-page')
]