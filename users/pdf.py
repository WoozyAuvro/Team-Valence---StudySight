import os
from openai import OpenAI
import pymysql
import fitz
import re, time
from tqdm import tqdm
from .models import ProgressTracker

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
media_dir = os.path.join(BASE_DIR, 'media')
file_path = os.path.join(media_dir, 'curriculum', 'text-to-embed.txt')

def embed_text(pakhi):
    client = OpenAI()
    # with open(pakhi, "r") as f:
    #    text = f.read()
    #print(pakhi)
    response = client.embeddings.create(
        input=f"{pakhi}",
        model="text-embedding-3-small"
    )

    #print(response.data[0].embedding)
    vector = response.data[0].embedding
    data = pakhi
    return data, vector


def sql_insert(text, vector, table):
    m_vector = f'JSON_ARRAY_PACK("{vector}")'
    connection = pymysql.connect(
        host='svc-3482219c-a389-4079-b18b-d50662524e8a-shared-dml.aws-virginia-6.svc.singlestore.com',
        user='auvro',
        password='N1IzBViYciX1twh33PUzmGgIf6NwIdz4',
        database='studysight',
        port=3333,  # Default MySQL port
        ssl={'ssl': {
            'ca': 'singlestore_bundle.pem',  # Path to the CA bundle
        }}
    )

    # Create a cursor object
    cursor = connection.cursor()

    # Example: Inserting data into a table
    sql_query = rf'CREATE TABLE IF NOT EXISTS {table} (text TEXT, vector BLOB);'  # Example data
    cursor.execute(sql_query)
    sql_query = rf'INSERT INTO {table} (text, vector) VALUES ("{text}", JSON_ARRAY_PACK("{vector}"))'  # Example data
    #print(sql_query)
    cursor.execute(sql_query)

    # Commit changes and close connection
    connection.commit()
    connection.close()


def img_to_text():
    import base64
    client = OpenAI()
    # OpenAI API Key
    api_key = os.environ("OPENAI_API_KEY")

    # Function to encode the image
    def encode_image(image_path):
        with open(image_path, "rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    # Path to your image
    image_path = os.path.join(media_dir, 'curriculum', 'extract.jpg')

    # Getting the base64 string
    base64_image = encode_image(image_path)

    response = client.chat.completions.create(
        model="gpt-4-vision-preview",
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "just extract all the text from the image. NO ADDiTIONAL WORDS"},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                        },
                    },
                ],
            }
        ],
        max_tokens=300,
    )
    resp = response.choices[0].message.content
    #print(resp)
    return resp

def pdf_extraction(pdf_path):
    doc = fitz.open(pdf_path)
    # Access the first page of the PDF
    for page_number in range(doc.page_count):
        page = doc.load_page(page_number)
        text = page.get_text()
        #print(text)
        with open(file_path, "a+", encoding="utf-8") as f:
            f.write(text)

    doc.close()
'''
def pdf_extraction(pdf_path):
    doc = fitz.open(pdf_path)

    for page_number in range(doc.page_count):
        page = doc.load_page(page_number)

    # Extract text from the page
    text = page.get_text()
    print(text)
    if text == '':
        # Render the page to an image
        pixmap = page.get_pixmap()
        pixmap._writeIMG(format_='jpg', filename=os.path.join(media_dir, 'curriculum', 'extract.jpg'), jpg_quality="100")  # Save the image as PNG
        resp = img_to_text()
        with open(file_path, "w") as f:
            f.write(resp)
        return resp
        doc.close()
    else:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text)
            # return text
        # Close the document
        doc.close()'''

def send(patha, table):
    # Path to the text file
    pdf_path = os.path.join(media_dir, patha)
    #print(pdf_path)
    pdf_extraction(pdf_path)
    try:
        # Open the text file
        with open(file_path, "r", encoding="utf-8") as file:
            # Read the content of the file
            content = file.read()

            # Split the content into chunks of 1000 characters each
            chunks = [content[i:i + 1000] for i in range(0, len(content), 1000)]

            total_chunks = len(chunks)
            processed_chunks = 0

            # Embed each chunk
            
            for chunk in tqdm(chunks, desc="Processing chunks", unit="chunk"):
                chunk = re.sub(r'\"+', '', chunk)
                text, vector = embed_text(chunk)
                sql_insert(text, vector, table)
                processed_chunks += 1
                progress_percentage = (processed_chunks / total_chunks) * 100
                send_progress(progress_percentage)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("")
            time.sleep(5)
            ProgressTracker.objects.all().delete()
            print("Insertion completed!")
            
    except FileNotFoundError:
        print(f"File not found: {file_path}")
    except Exception as e:
        print(f"An error occurred: {e}")


def send_progress(progress_percentage):
    instance = ProgressTracker()
    instance.percentage = progress_percentage
    instance.save()

def querie():
    connection = pymysql.connect(
        host='svc-3482219c-a389-4079-b18b-d50662524e8a-shared-dml.aws-virginia-6.svc.singlestore.com',
        user='auvro',
        password='N1IzBViYciX1twh33PUzmGgIf6NwIdz4',
        database='studysight',
        port=3333,  # Default MySQL port
        ssl={'ssl': {
            'ca': 'singlestore_bundle.pem',  # Path to the CA bundle
        }}
    )
    popmpo = os.path.join(media_dir, 'curriculum', 'pompom.txt')
    with open(popmpo, "r", encoding="utf-8") as file:
        # Read the content of the file
        content = file.read()

    a, vector = embed_text(content)
    # Create a cursor object
    cursor = connection.cursor()

    # Define the SQL query
    sql_query = f"""
        SELECT text, dot_product(vector, JSON_ARRAY_PACK("{vector}")) AS score
from myvectortable
order by score desc
limit 1;
    """

    try:
        # Execute the SQL query
        cursor.execute(sql_query)

        # Fetch all the rows
        rows = cursor.fetchall()

        # Process the fetched data
        for row in rows:
            text, score = row
            print(f"Text: {text}, Score: {score}")

    except Exception as e:
        print(f"Error: {e}")

    finally:
        # Close the cursor and connection
        cursor.close()
        connection.close()

def querie_here(toSearch, limit, table):
    connection = pymysql.connect(
    host='svc-3482219c-a389-4079-b18b-d50662524e8a-shared-dml.aws-virginia-6.svc.singlestore.com',
    user='auvro',
    password='N1IzBViYciX1twh33PUzmGgIf6NwIdz4',
    database='studysight',
    port=3333,  # Default MySQL port
    ssl={'ssl': {
        'ca': 'singlestore_bundle.pem',  # Path to the CA bundle
    }}
    )
    a, vector = embed_text(toSearch)
    # Create a cursor object
    cursor = connection.cursor()
    # Define the SQL query
    sql_query = f"""
        SELECT text, dot_product(vector, JSON_ARRAY_PACK("{vector}")) AS score
from {table}
order by score desc
limit 20;
    """
    try:
        # Execute the SQL query
        cursor.execute(sql_query)
        # Fetch all the rows
        rows = cursor.fetchall()
        # Process the fetched data
        phull_text = ""
        for row in rows:
            text, score = row
            print(f"Score: {score}")
            phull_text = phull_text + text
            if len(phull_text) > (limit-1)*1000:
                break
        return phull_text

    except Exception as e:
        print(f"Error: {e}")

    finally:
        # Close the cursor and connection
        cursor.close()
        connection.close()
