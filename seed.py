import psycopg2
import ollama

# 1. Connect to your local Postgres Database
# (These match the credentials in your docker-compose.yml file)
conn = psycopg2.connect(
    dbname="neurokart",
    user="admin",
    password="password123",
    host="localhost",
    port="5432"
)
cursor = conn.cursor()

# 2. Our Dummy Data (The "Inventory")
products = [
    "MacBook Pro M3 - High performance laptop for coding and video editing",
    "Nike Pegasus 40 - Water resistant running shoes for rainy weather",
    "Sony WH-1000XM5 - Noise cancelling headphones for deep work",
    "Logitech MX Master 3S - Ergonomic mouse for productivity",
    "Kindle Paperwhite - E-reader with warm light for reading at night",
    "Dyson V15 Detect - Cordless vacuum cleaner for smart home",
    "Arduino Starter Kit - Microcontroller board for IoT projects",
    "Herman Miller Aeron - Ergonomic office chair for long coding sessions",
    "Raspberry Pi 5 - Compact computer for home automation and servers",
    "Keychron Q1 Pro - Mechanical keyboard with hot-swappable switches",
    "Nike Air Max 270 - Lightweight cushioned sneakers with visible Air unit",
    "Nike Air Force 1 - Classic white leather basketball shoes",
    "Nike ZoomX Vaporfly - Professional marathon racing shoes",
    "Nike Metcon 8 - Cross-training shoes for gym workouts",
    "Nike React Infinity Run - Stability running shoes for injury prevention"
]

print("🌱 Starting to seed database...")

# 3. The Loop: AI Vectorization -> Database Insertion
for product_text in products:
    print(f"Processing: {product_text[:20]}...")
    
    # A. Ask Ollama to turn text into numbers (Vector)
    # Make sure you ran 'ollama pull nomic-embed-text' in your terminal first!
    response = ollama.embeddings(model='nomic-embed-text', prompt=product_text)
    embedding = response['embedding']
    
    # B. Insert into Database
    # We split the string to simulate a Name vs Description (just for this demo)
    name = product_text.split(" - ")[0]
    desc = product_text
    
    cursor.execute(
        "INSERT INTO products (name, description, price, embedding) VALUES (%s, %s, %s, %s)",
        (name, desc, 99.99, embedding)
    )

# 4. Save and Close
conn.commit()
cursor.close()
conn.close()
print("✅ Success! Database populated with AI vectors.")