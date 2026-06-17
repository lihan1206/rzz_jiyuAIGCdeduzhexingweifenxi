import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'reader_data.db')

def get_db_connection():
    # 使用标准库实现数据库连接，避免引入重型ORM以满足轻量级架构要求
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def execute_query(query, args=(), fetch_one=False, fetch_all=False, commit=False):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(query, args)
        if commit:
            conn.commit()
            return cursor.lastrowid
        if fetch_one:
            return cursor.fetchone()
        if fetch_all:
            return cursor.fetchall()
    finally:
        conn.close()
