from django.http import HttpResponse
from openai import OpenAI
import base64
import requests

def process_chatbot_input(uploaded_image, prompt):
    client = OpenAI()

    response = client.chat.completions.create(
    model="gpt-4-vision-preview",
    messages=[
        {
        "role": "user",
        "content": [
            {"type": "text", "text": f"you are a guideline giver. this is the student prompt: {prompt}"},
            {
            "type": "image_url",
            "image_url": {
                "url": f"data:image/jpeg;base64,{uploaded_image}",
            },
            },
        ],
        }
    ],
    max_tokens=300,
    )
    resp= response.choices[0].message.content
    print(resp)
#    responsep = f"Received image: {uploaded_image}, Prompt: {prompt}"
    return resp
