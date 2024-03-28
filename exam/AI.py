import base64
import requests
import json

# OpenAI API Key
api_key = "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"

# Function to encode the image
def encode_image(image_path):
  with open(image_path, "rb") as image_file:
    return base64.b64encode(image_file.read()).decode('utf-8')
  
def jsonContent(str):
  data = json.loads(str)
  try:
    resp = data["choices"][0]["message"]["content"]
    return resp
  except KeyError:
    return str

def NpromptQA(Nimage_path, query, max_tokens, temperature):

  base64_images = [None] * len(Nimage_path)
  
  i = 0
  for x in Nimage_path:
    base64_images[i] = encode_image(x)
    i=i+1

  headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
  }

  payload = {
    "model": "gpt-4-vision-preview",
    "messages": [
      {
        "role": "user",
        "content": []
      }
    ],
    "max_tokens": max_tokens,
    "temperature": temperature
}

# Construct the constant part of the message
  constant_message_part = {
    "type": "text",
    "text": query
  }
  complete_message = constant_message_part.copy()
  for message in payload["messages"]:
    message["content"].append(complete_message)
# Iterate over the list of base64 images
  for base64_image in base64_images:
    # Construct the image part for each base64 image
    image_message_part = {
        "type": "image_url",
        "image_url": {
            "url": f"data:image/jpeg;base64,{base64_image}",
            "detail": "high"
        }
    }
    # Combine the constant part and the image part to form the complete message
    for message in payload["messages"]:
      message["content"].append(image_message_part)
  
  response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
  return response

def promptQA(image_path, query, max_tokens, temperature):

  base64_image = encode_image(image_path)

  headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {api_key}"
  }

  payload = {
    "model": "gpt-4-vision-preview",
    "messages": [
      {
        "role": "user",
        "content": [
         {
            "type": "text",
            "text": query
          },
          {
            "type": "image_url",
            "image_url": {
              "url": f"data:image/jpeg;base64,{base64_image}",
              "detail": "high"
            }
          }
        ]
      }
    ],
    "max_tokens": max_tokens,
    "temperature": temperature
  }

  response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload)
  return response

"""
img = ["D:/Downloads/Physics [BV-1].jpg",
       "D:/Downloads/Physics [BV-2].jpg"
      ]
ans = NpromptQA(img, "What do you think these papers are about?", 300, 0.3)
print(jsonContent(ans.content)) #what jsonContent does is simply fetch out the main output, removing all other useless stuff like finish_codes and the like
"""


