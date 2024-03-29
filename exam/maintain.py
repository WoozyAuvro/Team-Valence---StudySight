from .models import Exam, exam_stats, results, ImageData, Question

def cleanup():
    Exam.objects.all().delete()
    exam_stats.objects.all().delete()
    Question.objects.all().delete()
    ImageData.objects.all().delete()
    results.objects.all().delete()