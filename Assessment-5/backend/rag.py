from groq import Groq
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import os
from pypdf import PdfReader

API_KEY = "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"
client = Groq(api_key=API_KEY)

embed_model = SentenceTransformer("all-MiniLM-L6-v2")

def load_chunks(text, source, chunk_size=200):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk_text = text[start:end]
        chunks.append({"text": chunk_text, "source": source})
        start = end
    return chunks

def load_file(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        txt = page.extract_text()
        if txt:
            text += txt
    return text

def load_folders(folder_path):
    all_chunks = []
    for file in os.listdir(folder_path):
        file_path = os.path.join(folder_path, file)
        text = load_file(file_path)
        chunks = load_chunks(text, file)
        all_chunks.extend(chunks)
    return all_chunks

def embedding(chunks):
    texts = [c["text"] for c in chunks]
    return embed_model.encode(texts)

def create_index(embedded_data):
    dim = embedded_data.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embedded_data))
    return index

def search(chunks, query, index, top_k=2):
    query_embed = embed_model.encode([query])
    distance, indices = index.search(np.array(query_embed), top_k)
    return [chunks[i] for i in indices[0]]

def response(query, context):
    context_data = ""
    for data in context:
        context_data += data["text"] + "\n"

    prompt = f"""
Answer only from the following context:
{context_data}

Question: {query}
"""

    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}]
    )
    return res.choices[0].message.content

def pipeline(query):
    chunks = load_folders("docs")
    embedded_data = embedding(chunks)
    index = create_index(embedded_data)
    result = search(chunks, query, index)
    answer = response(query, result)
    policies = [r["text"] for r in result]
    return answer,policies
