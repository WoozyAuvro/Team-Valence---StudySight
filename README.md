How to Install?

Step 1: Save your OpenAi API KEY in system environmental variables, as: OPENAI_API_KEY="sk-...."

Step 2: Download the zip

Step 3: Create a Python virtual environment (oh btw, you must have python 3.11+ installed first) and **activate it in the **folder of the extracted zip file (alongside .vscode, exams, home, assistant, manage.py, and all the other stuff).

   i) Open CMD and CD to the extracted project folder first.
   
   ii) py -m venv venv
   
   iii) venv\Scripts\activate

Step 4: Run pip install -r requirements.txt (install all the dependencies)

Step 4: Run py manage.py makemigrations

Step 5: py manage.py migrate

Step 6: py manage.py runserver

Then the server will run. Go to localhost:8000 to access it.
1) Then, have FUN! Create a user, login, upload PDFs in the profile page for curriculum integration, fill up the Exam form, Generate questions, take an Exam!
2) Go to exams page after uploading a pdf in profile. (The PDF will be saved as embedded vector database in our singlestore databse. The account details are in users/pdf.py)
3) Then, select Generate questions from uploaded Books checkmark. Select context size, pdf name, and all the other fields. Then click submit and have a nice time taking exams!
4) For non-pdf (generic) exams, select Generate questions Generally checkmark. Then fill up the form and submit. (No need to fill up context size and pdf name this time!)
5) In assistants page, you can ask questions about images. It's basically simple version of ChatGPT-4, so not a big deal.
6) In profile page, you can check your statistics.
7) If you logout and create a new user, you won't find the previous statistics and PDF book list as it is a new user. You've to upload new PDFs for this new user and take new exams.
8) ***WARNING: PDF file must contain selectable/copyable text. If the pages are scanned images, then it won't work. Python we're using Fitz library's get_text() method, and we haven't implemented OCR for scanned pdfs as it would be a heavy task for large PDFs (pages > 40-50)
9) ****NOTE: The project's media/image, media/pdfs folders already contain already contain some images and PDFs. They were used for our testing and debugging purposes. You may not use them as they were uploaded during the experimental version. Especially, there is a scanned "English For Today" PDF in the media/pdfs folder, so trying to test the PDF embedding feature with such files won't work.

DETAILS ON DIFFERENT PAGES:
1) Home: Bringing everything together.
2) Exam: There is a form. For PDF-based exams, you've to select "Generate Questions from Uploaded Books", besides, select the context size (downloaded from our SingleStore Vector Database and RAG query) and PDF file name.
   i) For Non-PDF generic exams, select "Generate Questions Generally" and leave the context size and pdf file name empty.
   ii) Then, fill up the rest of the form according to your preferences.
3) Stats: Exam results appear here.
4) Profile: PDF uploading and embedding is done here. And by the way, our single store vector DB credentials are inside the users/pdf.py file. You may replace it with yours.
5) Assistants: You may call it a mini ChatGPT-4. It is self-explanatory.
6) Login/Logout: Create or switch between users. Note: EXAMS, RESULTS, PDF FILES, etc. are associated with the username. Once you switch to a new user, the details of the previous user will be gone.

BASIC PROJECT STRUCTURE AND FUNCTIONALITY (FINAL VERSION):
1) Django Web Framework for server-side coding.
2) Python + HTML + CSS + JS
3) Uses exam/AI.py for question generation and GPT4-V Image prompting functions.
4) exam/views.py defines functions on how exam requests are handled from Submitting the initial form up until evaluation.
5) We use the SingleStore Vector database to store PDFs as vectors. Credentials are in users/pdf.py
6) OpenAI's embeddings are used to embed PDFs and upload them. Embedding, Vector DB Querying, Uploading, etc. are defined in users/pdf.py (Basically RAG)
7) The templates folder of each app (exam, assistant, home, profile, etc.) contains HTML and CSS codes.
8) views.py of each folder contains endpoint programming.
9) models.py of each folder contains db.sqlite3 table parameters. These models are used for storing data in db.squlite3 (Exam details, results, questions, uploaded files, user creds, etc.)
10) media/images folder contains uploaded images during the Exam and Assistant Queries.
11) media/pdfs folder contains uploaded and embedded PDF files.
12) media/curriculum contains a SingleStore DB SSL Certificate file and a text_to_embed.txt (used for embedding and uploading purposes in users/pdf.py)
13) ***WARNING: PDF file must contain selectable/copyable text. If the pages are scanned images, then it won't work. Python we're using Fitz library's get_text() method, and we haven't implemented OCR for scanned PDFs as it would be a heavy task for large PDFs (pages > 40-50)
14) ****NOTE: The project's media/image, media/pdfs folders already contain already contain some images and PDFs. They were used for our testing and debugging purposes. You may not use them as they were uploaded during the experimental version. Especially, there is a scanned "English For Today" PDF in the media/pdfs folder, so trying to test the PDF embedding feature with such files won't work.

OUR TEST RESULTS DURING EXPERIMENTAL VERSION:
1) We've tested the curriculum integration feature with PDFs of pages > 50, and it worked just fine.
2) Exams with 10+ Questions and different settings. The evaluation results are quite good in any circumstances.
