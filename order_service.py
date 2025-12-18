from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import pika
import json
import psycopg2 # We need this now
from jose import jwt
from typing import Optional
from datetime import datetime

app = FastAPI()

SECRET_KEY = "my_super_secret_key_for_interviews"
ALGORITHM = "HS256"

# DATABASE CONNECTION
import os

import time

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

class OrderRequest(BaseModel):
    product_id: int
    quantity: int = 1
    negotiated_price: Optional[float] = None

def verify_token(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Token")
    try:
        token = authorization.split(" ")[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload["sub"]
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid Token")

@app.post("/order")
def place_order(order: OrderRequest, authorization: str = Header(None)):
    username = verify_token(authorization)
    
    # RabbitMQ Logic
    rabbit_host = os.getenv("RABBITMQ_HOST", "localhost")
    connection = pika.BlockingConnection(pika.ConnectionParameters(rabbit_host))
    channel = connection.channel()
    channel.queue_declare(queue='order_queue')
    
    final_price = order.negotiated_price if order.negotiated_price else 99.99
    
    order_data = {
        "order_id": f"ORD-{int(datetime.now().timestamp())}",
        "user": username,
        "product_id": order.product_id,
        "quantity": order.quantity,
        "final_price": final_price,
        "status": "PROCESSING",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    channel.basic_publish(exchange='', routing_key='order_queue', body=json.dumps(order_data))
    connection.close()
    
    return {"message": "Order placed!", "details": order_data}

# NEW: READ FROM DATABASE
@app.get("/orders/{username}")
def get_user_orders(username: str, authorization: str = Header(None)):
    requester = verify_token(authorization)
    if requester != username:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Fetch from real SQL Table
    cursor.execute("""
        SELECT order_id, order_date, product_id, final_price, status 
        FROM orders 
        WHERE user_name = %s 
        ORDER BY order_date DESC
    """, (username,))
    
    rows = cursor.fetchall()
    conn.close()
    
    # Format for Frontend
    results = []
    for r in rows:
        results.append({
            "order_id": r[0],
            "date": r[1],
            "product_id": r[2],
            "final_price": float(r[3]),
            "status": r[4]
        })
        
    return results