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
        port=3333,  
        ssl={'ssl': {
            'ca': 'singlestore_bundle.pem', 
        }}
    )

    cursor = connection.cursor()

    sql_query = rf'CREATE TABLE IF NOT EXISTS {table} (text TEXT, vector BLOB);'  
    cursor.execute(sql_query)
    sql_query = rf'INSERT INTO {table} (text, vector) VALUES ("{text}", JSON_ARRAY_PACK("{vector}"))'  # Example data
    #print(sql_query)
    cursor.execute(sql_query)

    connection.commit()
    connection.close()


def pdf_extraction(pdf_path):
    doc = fitz.open(pdf_path)
    for page_number in range(doc.page_count):
        page = doc.load_page(page_number)
        text = page.get_text()
        #print(text)
        with open(file_path, "a+", encoding="utf-8") as f:
            f.write(text)

    doc.close()

def send(patha, table):
    pdf_path = os.path.join(media_dir, patha)
    pdf_extraction(pdf_path)
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()
            chunks = [content[i:i + 1000] for i in range(0, len(content), 1000)]

            total_chunks = len(chunks)
            processed_chunks = 0
            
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


def querie_here(toSearch, limit, table):
    connection = pymysql.connect(
    host='svc-3482219c-a389-4079-b18b-d50662524e8a-shared-dml.aws-virginia-6.svc.singlestore.com',
    user='auvro',
    password='N1IzBViYciX1twh33PUzmGgIf6NwIdz4',
    database='studysight',
    port=3333,  
    ssl={'ssl': {
        'ca': 'singlestore_bundle.pem',  
    }}
    )
    a, vector = embed_text(toSearch)
    cursor = connection.cursor()
    sql_query = f"""
        SELECT text, dot_product(vector, JSON_ARRAY_PACK("{vector}")) AS score
from {table}
order by score desc
limit 20;
    """
    try:
        cursor.execute(sql_query)
        rows = cursor.fetchall()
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
        cursor.close()
        connection.close()
