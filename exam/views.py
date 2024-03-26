# myapp/views.py
from django.shortcuts import render, redirect
from .models import InputData

def exampage(request):
    if request.method == 'POST':
        edulevel = request.POST.get('edulevel')
        subject = request.POST.get('subject')
        sub_subjects = request.POST.getlist('sub_subject')

        # Concatenate all sub-subjects into a single string separated by commas
        sub_subjects_str = ', '.join(sub_subjects)

        input_data = InputData.objects.create(edulevel=edulevel, subject=subject, sub_subjects=sub_subjects_str)
        input_data.save()

        return redirect('input_form')  # Redirect to the same page after submission

    return render(request, 'input_form.html')
