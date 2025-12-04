import sqlite3
import json
from datetime import datetime
import os

class Database:
    def __init__(self, db_name="digikala.db"):
        self.db_name = db_name
        self.init_db()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT UNIQUE,
            title TEXT,
            price INTEGER,
            category TEXT,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            comment_text TEXT,
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
        """)
        conn.commit()
        conn.close()
        print("✅ دیتابیس ساخته شد!")
    
    def save_product(self, data):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
            INSERT OR REPLACE INTO products 
            (product_id, title, price, category, summary)
            VALUES (?, ?, ?, ?, ?)
            """, (data.get("product_id"), data.get("title"), 
                  data.get("price", 0), data.get("category", "موبایل"), 
                  data.get("summary", "")))
            
            cursor.execute("SELECT id FROM products WHERE product_id = ?", 
                          (data.get("product_id"),))
            row = cursor.fetchone()
            if row:
                for comment in data.get("comments", []):
                    cursor.execute("INSERT INTO comments (product_id, comment_text) VALUES (?, ?)", 
                                  (row["id"], comment))
            
            conn.commit()
            print(f"💾 ذخیره شد: {data.get(title,)[:20]}")
        except Exception as e:
            print(f"❌ خطا: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def get_all_products(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, product_id, title, price, category FROM products ORDER BY id DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    
    def get_product(self, product_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        product = cursor.fetchone()
        if not product:
            return None
        cursor.execute("SELECT comment_text FROM comments WHERE product_id = ?", (product_id,))
        comments = [row["comment_text"] for row in cursor.fetchall()]
        conn.close()
        return {
            "id": product["id"],
            "product_id": product["product_id"],
            "title": product["title"],
            "price": product["price"],
            "category": product["category"],
            "summary": product["summary"],
            "comments": comments,
            "created_at": product["created_at"]
        }

db = Database()
