import psycopg2
from datetime import datetime

try:
    # Connect to database
    conn = psycopg2.connect(
        dbname='neurokart', 
        user='admin', 
        password='password123', 
        host='localhost', 
        port='5432'
    )
    cursor = conn.cursor()
    
    # Get total orders count
    cursor.execute('SELECT COUNT(*) FROM orders')
    total = cursor.fetchone()[0]
    print(f"\n{'='*100}")
    print(f"📊 DATABASE STATUS")
    print(f"{'='*100}")
    print(f"Total orders in database: {total}")
    
    if total > 0:
        # Get last 15 orders
        cursor.execute('''
            SELECT order_id, user_name, product_id, final_price, status, order_date 
            FROM orders 
            ORDER BY order_date DESC 
            LIMIT 15
        ''')
        rows = cursor.fetchall()
        
        print(f"\n📦 LAST 15 ORDERS:")
        print(f"{'='*100}")
        print(f"{'Order ID':<20} {'User':<15} {'Product':<10} {'Price':<10} {'Status':<12} {'Date':<25}")
        print(f"{'-'*100}")
        
        for row in rows:
            order_id, user_name, product_id, price, status, order_date = row
            print(f"{order_id:<20} {user_name:<15} {product_id:<10} ${price:<9.2f} {status:<12} {str(order_date):<25}")
        
        # Get orders by user
        print(f"\n👥 ORDERS BY USER:")
        print(f"{'='*100}")
        cursor.execute('''
            SELECT user_name, COUNT(*) as order_count, SUM(final_price) as total_spent
            FROM orders
            GROUP BY user_name
            ORDER BY order_count DESC
        ''')
        user_stats = cursor.fetchall()
        
        for user, count, total in user_stats:
            print(f"User: {user:<15} | Orders: {count:<5} | Total Spent: ${total:.2f}")
    else:
        print("\n⚠️  No orders found in database!")
        print("Possible reasons:")
        print("  1. RabbitMQ worker (inventory_worker.py) is not running")
        print("  2. Orders are still in RabbitMQ queue waiting to be processed")
        print("  3. Database connection issue in worker")
    
    conn.close()
    print(f"\n{'='*100}")
    print("✅ Database check complete!")
    print(f"{'='*100}\n")
    
except psycopg2.OperationalError as e:
    print(f"\n❌ ERROR: Could not connect to database!")
    print(f"Details: {e}")
    print("\n💡 Make sure PostgreSQL is running:")
    print("   docker ps | findstr neurokart_db")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
