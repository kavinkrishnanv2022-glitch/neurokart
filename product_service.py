from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import psycopg2
import os
import ollama
import time
from functools import lru_cache

app = FastAPI()

# --- CONFIGURATION ---
ollama_host = os.getenv("OLLAMA_HOST", "http://host.docker.internal:11434")
client = ollama.Client(host=ollama_host)

def get_db_connection():
    db_host = os.getenv("DB_HOST", "localhost")
    retries = 5
    while retries > 0:
        try:
            return psycopg2.connect(
                dbname="neurokart", 
                user="admin", 
                password="password123",
                host=db_host, 
                port="5432"
            )
        except psycopg2.OperationalError:
            print(f"⏳ Database not ready... retrying in 2s ({retries} left)")
            time.sleep(2)
            retries -= 1
    raise Exception("❌ Could not connect to Database after 5 attempts")

@app.get("/")
def home():
    return {"message": "NeuroKart Product Service (Standard Mode) is running!"}

# --- DATA MODELS ---
class QuestionRequest(BaseModel):
    question: str

class NegotiationRequest(BaseModel):
    product_id: int
    product_name: str
    current_price: float
    user_offer: float

class PitchRequest(BaseModel):
    user_query: str

# --- ENDPOINTS ---

# Cache for embeddings (stores last 100 queries)
@lru_cache(maxsize=100)
def get_cached_embedding(query: str):
    """Generate embedding with caching to avoid repeated Ollama calls."""
    response = client.embeddings(model='nomic-embed-text', prompt=query)
    return response['embedding']

# 1. SEMANTIC SEARCH (Hybrid: Vector + Keyword Boost)
@app.get("/search")
def search_products(q: str):
    print(f"🔎 Searching for: {q}")
    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create Embedding with caching (FAST: ~0.01s for cached queries)
        query_vector = get_cached_embedding(q)
        
        # Extract meaningful keywords from query (remove common words and short words)
        stop_words = {'find', 'search', 'show', 'get', 'looking', 'need', 'want', 'for', 'me', 'the', 'a', 'an', 'i', 'pro', 'kit', 'max'}
        keywords = [word for word in q.lower().split() if word not in stop_words and len(word) > 3]
        keyword_conditions = ' OR '.join(['LOWER(name) LIKE %s' for _ in keywords] + ['LOWER(description) LIKE %s' for _ in keywords])
        keyword_patterns = [f'%{keyword}%' for keyword in keywords] * 2  # For name and description
        
        # Hybrid Search: Vector similarity + keyword boost
        # Boost similarity by 0.2 if any keyword appears in name or description
        sql = f"""
            SELECT id, name, description, price, 
                   CASE 
                       WHEN {keyword_conditions if keywords else 'FALSE'} THEN
                           LEAST(1.0, (1 - (embedding <=> %s::vector)) + 0.2)
                       ELSE
                           1 - (embedding <=> %s::vector)
                   END AS similarity 
            FROM products 
            WHERE (1 - (embedding <=> %s::vector)) > 0.68 
               {('OR ' + keyword_conditions) if keywords else ''}
            ORDER BY similarity DESC 
            LIMIT 5;
        """
        
        params = keyword_patterns + [query_vector, query_vector, query_vector] + keyword_patterns
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        
        results = []
        for row in rows:
            results.append({
                "id": row[0],
                "name": row[1],
                "description": row[2],
                "price": float(row[3]),
                "similarity": float(row[4])
            })
            
        return results
        
    except psycopg2.Error as db_error:
        print(f"❌ Database Error: {db_error}")
        return []
    except Exception as e:
        print(f"❌ Search Error: {e}")
        return []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

# 2. SENTIENT AI PITCH (Safe Feature)
import re # <--- 1. Make sure to import 're'

# --- 2. Add the cleaning function here (Global scope) ---
def clean_pitch_text(text):
    text = re.sub(r'\[.*?\]', '', text)
    text = re.sub(r'(?i)^Cut to.*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^(Voiceover|User):', '', text, flags=re.MULTILINE)
    cleaned_lines = [line.strip() for line in text.split('\n') if line.strip()]
    return "\n".join(cleaned_lines)

@app.post("/products/{product_id}/pitch")
def get_product_pitch(product_id: int, request: PitchRequest):
    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name, description, price FROM products WHERE id = %s", (product_id,))
        product = cursor.fetchone()
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    name, description, price = product

    # Simple Personality Logic
    personality = "helpful assistant"
    if "Nike" in name: personality = "energetic athlete"
    elif "Gaming" in name: personality = "tech geek"
    
    prompt = f"""
    You are the product "{name}".
    Personality: {personality}
    User Search: "{request.user_query}"
    Specs: "{description}"
    Write a short sales pitch convincing the user to buy you.
    """

    try:
        response = client.generate(model="tinyllama", prompt=prompt)
        
        # --- 3. CALL THE FUNCTION HERE ---
        raw_pitch = response['response']
        clean_pitch = clean_pitch_text(raw_pitch)
        
        return {"pitch": clean_pitch} # Return the cleaned version
        
    except Exception as e:
        # It's good practice to print the error so you can see it in your terminal
        print(f"Error generating pitch: {e}")
        return {"pitch": "I am the best product for you!"}

# 3. PRICE NEGOTIATION (Safe Feature)
@app.post("/negotiate")
def negotiate_price(req: NegotiationRequest):
    min_price = req.current_price * 0.90
    accepted = req.user_offer >= min_price
    
    prompt = f"""
    You are a shopkeeper. 
    Product: {req.product_name} (${req.current_price})
    Offer: ${req.user_offer}
    Decision: {"ACCEPT" if accepted else "REJECT"}
    Response (1 short sentence):
    """
    
    try:
        ai_resp = client.generate(model='tinyllama', prompt=prompt)
        reply = ai_resp['response']
    except:
        reply = "I can't decide."

    return {
        "accepted": accepted,
        "reply": reply,
        "final_price": req.user_offer if accepted else req.current_price
    }

# 4. RAG CONSULTANT (Safe Feature)
@app.post("/ask")
def ask_ai(req: QuestionRequest):
    conn = None
    cursor = None
    
    try:
        response = client.embeddings(model='nomic-embed-text', prompt=req.question)
        query_vector = response['embedding']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
            SELECT name, description, price 
            FROM products 
            WHERE embedding <=> %s::vector < 0.60
            ORDER BY embedding <=> %s::vector 
            LIMIT 3;
        """
        cursor.execute(sql, (query_vector, query_vector))
        results = cursor.fetchall()
        
        if not results: 
            return {"answer": "No products found.", "products": []}

        context = "\n".join([f"- {r[0]}: {r[1]} (${r[2]})" for r in results])
        prompt = f"""
        User Question: "{req.question}"
        Inventory: {context}
        Recommend one product.
        """
        
        ai_resp = client.generate(model='tinyllama', prompt=prompt)
        return {"answer": ai_resp['response'], "products": results}

    except psycopg2.Error as db_error:
        print(f"❌ Database Error in ask_ai: {db_error}")
        return {"answer": "Database connection error.", "products": []}
    except Exception as e:
        print(f"❌ Error in ask_ai: {e}")
        return {"answer": "System error.", "products": []}
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()