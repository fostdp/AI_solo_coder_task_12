import sqlite3
from datetime import datetime, timedelta

conn = sqlite3.connect('lab.db')
cursor = conn.cursor()

dates = [
    datetime.now() - timedelta(days=2),
    datetime.now() - timedelta(days=1),
    datetime.now()
]

for i, d in enumerate(dates):
    cursor.execute('''
        INSERT INTO experiments (original_equation, balanced_equation, colored_html, created_at)
        VALUES (?, ?, ?, ?)
    ''', (
        f'H2 + O2 -> H2O (测试 {i+1})',
        f'2H2 + O2 -> 2H2O (测试 {i+1})',
        f'<div class="equation-result"><span class="coefficient">2</span><span class="element" style="color: #e74c3c">H</span><sub>2</sub> <span class="plus">+</span> <span class="element" style="color: #3498db">O</span><sub>2</sub> <span class="arrow">→</span> <span class="coefficient">2</span><span class="element" style="color: #e74c3c">H</span><sub>2</sub><span class="element" style="color: #3498db">O</span></div>',
        d.isoformat()
    ))

conn.commit()
print(f'插入了 {len(dates)} 条测试数据')

cursor.execute('SELECT DISTINCT DATE(created_at) FROM experiments ORDER BY date DESC')
dates = cursor.fetchall()
print(f'可用日期: {[d[0] for d in dates]}')

conn.close()
