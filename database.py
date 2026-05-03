import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Any

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab.db')


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            original_equation TEXT NOT NULL,
            balanced_equation TEXT NOT NULL,
            colored_html TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()


def save_experiment(original_equation: str, balanced_equation: str, colored_html: str) -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO experiments (original_equation, balanced_equation, colored_html, created_at)
        VALUES (?, ?, ?, ?)
    ''', (original_equation, balanced_equation, colored_html, datetime.now().isoformat()))
    
    experiment_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return experiment_id


def get_all_experiments() -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, original_equation, balanced_equation, colored_html, created_at
        FROM experiments
        ORDER BY created_at DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    experiments = []
    for row in rows:
        experiments.append({
            'id': row[0],
            'original_equation': row[1],
            'balanced_equation': row[2],
            'colored_html': row[3],
            'created_at': row[4]
        })
    
    return experiments


def get_experiments_by_date(date_str: str) -> List[Dict[str, Any]]:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, original_equation, balanced_equation, colored_html, created_at
        FROM experiments
        WHERE DATE(created_at) = ?
        ORDER BY created_at DESC
    ''', (date_str,))
    
    rows = cursor.fetchall()
    conn.close()
    
    experiments = []
    for row in rows:
        experiments.append({
            'id': row[0],
            'original_equation': row[1],
            'balanced_equation': row[2],
            'colored_html': row[3],
            'created_at': row[4]
        })
    
    return experiments


def get_available_dates() -> List[str]:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT DISTINCT DATE(created_at) as date
        FROM experiments
        ORDER BY date DESC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    return [row[0] for row in rows]


def delete_experiment(experiment_id: int) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM experiments WHERE id = ?', (experiment_id,))
    deleted = cursor.rowcount > 0
    
    conn.commit()
    conn.close()
    
    return deleted


def clear_all_experiments() -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM experiments')
    deleted_count = cursor.rowcount
    
    conn.commit()
    conn.close()
    
    return deleted_count > 0


def get_experiment_count() -> int:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT COUNT(*) FROM experiments')
    count = cursor.fetchone()[0]
    
    conn.close()
    
    return count
