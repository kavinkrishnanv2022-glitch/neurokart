import pika
import json
import psycopg2
import time
from datetime import datetime

# 1. SETUP DATABASE CONNECTION
import os

def get_db_connection():
    # Use environment variable 'DB_HOST' if available, otherwise default to 'localhost'
    db_host = os.getenv("DB_HOST", "localhost")
    return psycopg2.connect(
        dbname="neurokart", 
        user="admin", 
        password="password123",
        host=db_host, 
        port="5432"
    )

# 2. DEFINE THE WORK
def process_order(ch, method, properties, body):
    print(f"\n📦 RECEIVED ORDER: {body}")
    
    data = json.loads(body)
    
    # Simulate Processing
    print("   ... Verifying payment & stock ...")
    time.sleep(1) 
    
    # 3. SAVE TO POSTGRES (The Permanent Fix)
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        sql = """
        INSERT INTO orders (order_id, user_name, product_id, quantity, final_price, status, order_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(sql, (
            data['order_id'],
            data['user'],
            data['product_id'],
            data['quantity'],
            float(data['final_price']), # Ensure it's a number
            "CONFIRMED",
            data['date']
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        print(f"   ✅ Order {data['order_id']} saved to Database permanently.")
        
    except Exception as e:
        print(f"   ❌ Database Error: {e}")

    # Acknowledge completion
    ch.basic_ack(delivery_tag=method.delivery_tag)

# 3. CONNECT TO RABBITMQ WITH RETRY LOGIC
print("👷 Inventory Worker (Database Writer) starting...")
rabbit_host = os.getenv("RABBITMQ_HOST", "localhost")

# Retry connection to RabbitMQ
max_retries = 10
retry_delay = 3

for attempt in range(1, max_retries + 1):
    try:
        print(f"   🔄 Connecting to RabbitMQ (attempt {attempt}/{max_retries})...")
        connection = pika.BlockingConnection(pika.ConnectionParameters(rabbit_host))
        channel = connection.channel()
        print("   ✅ Connected to RabbitMQ successfully!")
        break
    except pika.exceptions.AMQPConnectionError as e:
        if attempt < max_retries:
            print(f"   ⚠️  Connection failed, retrying in {retry_delay}s...")
            time.sleep(retry_delay)
        else:
            print(f"   ❌ Failed to connect to RabbitMQ after {max_retries} attempts")
            raise e

channel.queue_declare(queue='order_queue')
channel.basic_qos(prefetch_count=1)
channel.basic_consume(queue='order_queue', on_message_callback=process_order)

print("   [*] Waiting for orders...")
channel.start_consuming()