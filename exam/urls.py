from django.urls import path
from .views import image_upload, exam_form, success_page, submit_questions, upload_images,upload_success, image_list
from .views import save_values, evaluate

urlpatterns = [
    path('exam/', exam_form, name='exam_form'),
    path('img/', image_upload, name='image_upload'),
    path('success/', success_page, name='success_page'),
    path('submit-url/', submit_questions, name='submit-page'),
    path('img2/', upload_images, name='upload_images'),
    path('img3/', upload_success, name='upload_success'),
    path('image-list/', image_list, name='image_list'),
    path('save-values/', save_values, name='save_values'),
    path('evaluate/', evaluate, name='evaluate')

]