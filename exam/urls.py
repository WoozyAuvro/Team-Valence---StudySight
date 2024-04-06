from django.urls import path
from .views import exam_form, success_page, submit_questions
from .views import save_values, evaluate, evaluateBook

urlpatterns = [
    path('exam/', exam_form, name='exam_form'),
    path('success/', success_page, name='success_page'),
    path('submit-url/', submit_questions, name='submit-page'),
    path('save-values/', save_values, name='save_values'),
    path('evaluate/', evaluate, name='evaluate'),
    path('evaluate-book/', evaluateBook, name='evaluate_book')
]