import sqlite3

conn = sqlite3.connect('lab.db')
cursor = conn.cursor()

cursor.execute('SELECT DISTINCT DATE(created_at) FROM experiments ORDER BY DATE(created_at) DESC')
dates = cursor.fetchall()
print(f'可用日期: {[d[0] for d in dates]}')

print('\n所有记录:')
cursor.execute('SELECT id, DATE(created_at), original_equation FROM experiments ORDER BY created_at DESC')
rows = cursor.fetchall()
for row in rows:
    print(f'  ID: {row[0]}, 日期: {row[1]}, 原始: {row[2]}')

conn.close()
