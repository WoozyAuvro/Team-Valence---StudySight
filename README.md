How to Install?
Step 1: Save your OpenAi API KEY in system environmental variables, as: OPENAI_API_KEY="sk-...."

Step 2: Download the zip

Step 3: Create a Python virtual environment (oh btw, you must have python installed first) and activate it in the folder of the extracted zip file

Step 4: Run pip install -r requirements.txt (install all the dependencies)

Step 4: Run py manage.py makemigrations

Step 5: py manage.py migrate

Step 6: py manage.py runserver

Then the server will run. Go to localhost:8000 for accessing it.
1) Then, have FUN! Create a user, login, upload pdfs in the profile page for curriculum integration, fill up the Exam form, Generate questions, take an Exam!
2) Go to exams page after uploading a pdf in profile. (The PDF will be saved as embedded vector database in our singlestore databse. The account details are in users/pdf.py)
3) Then, select Generate questions from uploaded Books checkmark. Select context size, pdf name, and all the other fields. Then click submit and have a nice time taking exams!
4) For non-pdf (generic) exams, select Generate questions Generally checkmark. Then fill up the form and submit. (No need to fill up context size and pdf name this time!)
5) In assistants page, you can ask questions about images. It's basically simple version of ChatGPT-4, so not a big deal.
6) In profile page, you can check your statistics.
7) If you logout and create a new user, you won't find the previous statistics and PDF book list as it is a new user. You've to upload new pdfs for this new user and take new exams.
