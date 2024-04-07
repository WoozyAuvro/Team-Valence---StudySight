import base64
import requests
import json
from openai import OpenAI
import os
import pytesseract
from PIL import Image
from users.pdf import querie_here
# OpenAI API Key
api_key = os.environ.get("OPENAI_API_KEY")

import re
phul_context = ""

from tenacity import (
    retry,
    stop_after_attempt,
    wait_random_exponential,
) 

def split_paragraphs(input_string):
    # Remove content from the start of the string up to the first occurrence of a serial number "1"
    input_string = re.sub(r'^.*?\b1\.\s*', '', input_string, flags=re.DOTALL)
    # Split the remaining string into paragraphs based on serial numbers
    paragraphs = re.split(r'\n(?=\d+\.\s*)', input_string)
    # Remove empty strings from the list
    paragraphs = [paragraph for paragraph in paragraphs if paragraph.strip()]
    return paragraphs

def split_paragraphs_NonEnglish(text):
    # Split the text into paragraphs based on double newlines
    paragraphs = text.split("\n\n")
    paragraphs = [paragraph for paragraph in paragraphs if paragraph.strip()]
    return paragraphs

def here():
  return os.getcwd()
# Function to encode the image
def encode_image(image_path):
  with open(os.getcwd() + image_path, "rb") as image_file:
    
    return base64.b64encode(image_file.read()).decode('utf-8')
  
def jsonContent(str):
  data = json.loads(str)
  try:
    resp = data["choices"][0]["message"]["content"]
    return resp
  except KeyError:
    return str

@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(10))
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
    "model": "gpt-4-1106-vision-preview",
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
    "model": "gpt-4-1106-vision-preview",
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
@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(10))
def GenerateQuestions(subject, subsubject, difficulty, grade, num_questions, language, typeqs, instruction):
  client = OpenAI()
  client.api_key = api_key
  if instruction == "":
    instruction = "Nothing"
  serial_number = ""
  if "English" in language or "english" in language:
    serial_number = "Each question must start with its serial number."
  else:
    serial_number = f"Each question must start with its serial number. The serial number must be in English although the rest of the output will be in {language}"

  if "English" in language or "english" in language:
    langnote = ""
  else:
    langnote = f"\n6. Question must be in {language}. And speak in {language} as if you are a native {language} speaker. Don't use weird language."
  response = client.chat.completions.create(
  model="gpt-4-turbo-preview",
  messages=[
    {"role": "system", "content": f"You are a {subject} teacher of {grade}, specialized in {subsubject}"},
    {"role": "user", "content": f"Instructions:\n1. Now, Generate {str(num_questions)} {typeqs} questions of {difficulty} difficulty from the last topic of the following topics: {subsubject}.\n2. Do not type anything else except the questions.\n3. There will be exactly two lines gap between two consecutive questions.\n4. {serial_number}\n5. Questions should be compatible with {grade} level.{langnote}\nAdditional Instruction: {instruction}"}
  ]
)
  full_qs = response.choices[0].message.content

# Split the input string into paragraphs based on the newline characte
  p = split_paragraphs(full_qs)
  if p[0].startswith("1."):
    return p
  else:
    p[0] = "1. " + p[0]
    paragraphs = p
    return paragraphs

@retry(wait=wait_random_exponential(min=1, max=60), stop=stop_after_attempt(10))
def GenerateQuestionsBook(subject, subsubject, difficulty, grade, num_questions, language, typeqs, instruction, limit, table):
  client = OpenAI()
  client.api_key = api_key
  if instruction == "":
    instruction = "Nothing"
  serial_number = ""
  if "English" in language or "english" in language:
    serial_number = "Each question must start with its serial number."
  else:
    serial_number = f"Each question must start with its serial number. The serial number must be in English although the rest of the output will be in {language}"

  if "English" in language or "english" in language:
    langnote = ""
  else:
    langnote = f"\n8. Question must be in {language}. And speak in {language} as if you are a native {language} speaker. Don't use weird language."
  phul_context = querie_here(f"{subsubject}", limit, table)
  response = client.chat.completions.create(
  model="gpt-4-turbo-preview",
  messages=[
    {"role": "system", "content": f"You are a {subject} teacher of {grade}, specialized in {subsubject}"},
    {"role": "user", "content": f"Here is some context for you:\n{phul_context}\n\nInstructions:\n1. Now, Generate {str(num_questions)} {typeqs} questions of {difficulty} difficulty from the provided context, also matching the following topics: {subsubject}.\n2. Questions must be from the provided context as well as matching with these topics: {subsubject}\n3. If it is not possible to generate questions of relevant topics from the provided context, then generate the questions on your own without using the context\n4. Do not type anything else except the questions.\n5. There will be exactly two lines gap between two consecutive questions.\n6. {serial_number}\n7. Questions should be compatible with {grade} level.{langnote}\nAdditional Instruction: {instruction}"}
  ]
)
  full_qs = response.choices[0].message.content

# Split the input string into paragraphs based on the newline characte
  p = split_paragraphs(full_qs)
  if p[0].startswith("1."):
    return p
  else:
    p[0] = "1. " + p[0]
    paragraphs = p
    return paragraphs



def img_to_text(path):
    image_path = path
    img = Image.open(image_path)
    os.environ['TESSDATA_PREFIX'] = 'D:/tesseract/tessdata'
    recognized_text = pytesseract.image_to_string(img, lang='ben')

    return recognized_text

def gpt4Query(system, user):
  client = OpenAI()
  client.api_key = api_key
  response = client.chat.completions.create(
  model="gpt-4-turbo-preview",
  messages=[
    {"role": "system", "content": system},
    {"role": "user", "content": user}
  ]
)
  return response.choices[0].message.content

