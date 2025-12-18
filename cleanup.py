import psycopg2

# Connect to your database
conn = psycopg2.connect(
    dbname="neurokart",
    user="admin",
    password="password123",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# The SQL command to clean up the bad data
delete_query = "DELETE FROM products WHERE description LIKE '%| NAME: Nike%';"

try:
    cur.execute(delete_query)
    rows_deleted = cur.rowcount
    conn.commit()  # This saves the changes
    print(f"Successfully deleted {rows_deleted} bad rows.")
except Exception as e:
    print("Error:", e)
    conn.rollback()

cur.close()
conn.close()