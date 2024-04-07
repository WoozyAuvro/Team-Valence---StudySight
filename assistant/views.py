from django.shortcuts import render
from .ai import process_chatbot_input
from exam.AI import NpromptQA, jsonContent
import base64
from django.contrib.auth.decorators import login_required
from exam.models import Image

@login_required(login_url='/user/login')
def chatbot(request):
    if request.method == 'POST':
        # Handle the POST request from the user
        uploaded_image = request.FILES.getlist('image')
        img_path = []
        for x in uploaded_image:
            Image.objects.create(image_file=x)
            img_path.append("\\media\\images\\" + str(x))
        prompt = request.POST.get('prompt')

        response = NpromptQA(img_path, prompt, 1000, 0.5)
        rep = jsonContent(response.content)
        return render(request, 'chatbot.html', {"responds": rep})
    else:
        # Render the initial chatbot interface template
        return render(request, 'chatbot.html')
