import base64
import requests
import json
from openai import OpenAI
import os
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
    input_string = re.sub(r'^.*?\b1\.\s*', '', input_string, flags=re.DOTALL)
    paragraphs = re.split(r'\n(?=\d+\.\s*)', input_string)
    paragraphs = [paragraph for paragraph in paragraphs if paragraph.strip()]
    return paragraphs

def split_paragraphs_NonEnglish(text):
    paragraphs = text.split("\n\n")
    paragraphs = [paragraph for paragraph in paragraphs if paragraph.strip()]
    return paragraphs

def here():
  return os.getcwd()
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

  constant_message_part = {
    "type": "text",
    "text": query
  }
  complete_message = constant_message_part.copy()
  for message in payload["messages"]:
    message["content"].append(complete_message)
  for base64_image in base64_images:
    image_message_part = {
        "type": "image_url",
        "image_url": {
            "url": f"data:image/jpeg;base64,{base64_image}",
            "detail": "high"
        }
    }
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

  p = split_paragraphs(full_qs)
  if p[0].startswith("1."):
    return p
  else:
    p[0] = "1. " + p[0]
    paragraphs = p
    return paragraphs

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

