import psycopg2
import ollama

# Connect to database
conn = psycopg2.connect(
    dbname="neurokart",
    user="admin",
    password="password123",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# More Nike products to add
nike_products = [
    "Nike Air Max 270 - Lightweight cushioned sneakers for everyday wear",
    "Nike Air Force 1 - Classic white leather basketball shoes",
    "Nike ZoomX Vaporfly - Professional racing shoes for marathon runners",
    "Nike Metcon 8 - Cross-training shoes for gym workouts and weightlifting",
    "Nike React Infinity Run - Stability running shoes to reduce injury"
]

print("🌱 Adding more Nike products...")

for product_text in nike_products:
    print(f"Processing: {product_text[:30]}...")
    
    # Generate embedding
    response = ollama.embeddings(model='nomic-embed-text', prompt=product_text)
    embedding = response['embedding']
    
    # Extract name and description
    name = product_text.split(" - ")[0]
    desc = product_text
    
    # Insert into database
    cursor.execute(
        "INSERT INTO products (name, description, price, embedding) VALUES (%s, %s, %s, %s)",
        (name, desc, 129.99, embedding)
    )

conn.commit()
cursor.close()
conn.close()
print("✅ Nike products added successfully!")
