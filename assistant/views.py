from django.shortcuts import render
from .ai import process_chatbot_input
import base64
from django.contrib.auth.decorators import login_required

@login_required(login_url='/user/login')
def chatbot(request):
    if request.method == 'POST':
        # Handle the POST request from the user
        uploaded_image = request.FILES.get('image')
        base64_encoded_image = base64.b64encode(uploaded_image.read()).decode('utf-8')
        prompt = request.POST.get('prompt')

        # Call the chatbot function to process the user's input
        response = process_chatbot_input(base64_encoded_image, prompt)
        # Render the chatbot interface template with the response
        #response = "hello asdihasdj asd asdaisjhd"
        return render(request, 'chatbot.html', {"responds": response})
    else:
        # Render the initial chatbot interface template
        return render(request, 'chatbot.html')
