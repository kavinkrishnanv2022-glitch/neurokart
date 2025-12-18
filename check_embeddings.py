import psycopg2

conn = psycopg2.connect(
    dbname='neurokart',
    user='admin',
    password='password123',
    host='localhost',
    port='5432'
)
cursor = conn.cursor()

# Check if embeddings exist
cursor.execute('SELECT id, name, embedding IS NOT NULL as has_embedding FROM products WHERE id <= 10 ORDER BY id')
rows = cursor.fetchall()

print('Embedding status for original products:')
for row in rows:
    status = "✓" if row[2] else "✗"
    print(f'{row[0]:2d}. {row[1]:30s} Embedding: {status}')

conn.close()
