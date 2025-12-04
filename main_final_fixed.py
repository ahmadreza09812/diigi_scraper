#!/usr/bin/env python3
"""
اسکرپر دیجیکالا - نسخه بدون خطا
"""

import requests
import sqlite3
import time
import json
from datetime import datetime

print("🤖 اسکرپر دیجیکالا - نسخه نهایی")
print("=" * 50)

# 1. ساخت دیتابیس
conn = sqlite3.connect("digikala_final_v2.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    digikala_id TEXT,
    title TEXT,
    price INTEGER,
    category TEXT,
    comments TEXT,
    summary TEXT,
    created_at TIMESTAMP
)
""")
conn.commit()

# 2. دریافت ورودی
search_keyword = input("چه محصولی جستجو شود؟ (مثلا: ماوس): ") or "ماوس"

try:
    product_count = int(input("چند محصول؟ (1-3): ") or "2")
    if product_count < 1:
        product_count = 1
    if product_count > 3:
        product_count = 3
except:
    product_count = 2

print("\n🔍 در حال جستجوی '" + search_keyword + "'...")

# 3. جستجو در دیجیکالا
try:
    url = "https://api.digikala.com/v1/search/"
    params = {"q": search_keyword, "page": 1, "size": product_count}
    
    response = requests.get(url, params=params, timeout=10)
    
    if response.status_code == 200:
        data = response.json()
        items = data.get("data", {}).get("products", [])
        
        print("✅ " + str(len(items)) + " محصول پیدا شد\n")
        
        saved_items = 0
        
        for i, item in enumerate(items, 1):
            # استخراج اطلاعات
            pid = item.get("id", "")
            title = item.get("title_fa", "بدون عنوان")
            price = item.get("default_variant", {}).get("price", {}).get("selling_price", 0)
            
            print("📦 محصول " + str(i) + ": " + title[:40] + "...")
            print("   💰 قیمت: " + format(price, ",") + " تومان")
            
            # دریافت نظرات
            comments_list = []
            if pid:
                try:
                    comment_url = "https://api.digikala.com/v1/product/" + str(pid) + "/comments/?page=1&count=3"
                    comment_resp = requests.get(comment_url, timeout=5)
                    if comment_resp.status_code == 200:
                        comment_data = comment_resp.json()
                        for c in comment_data.get("data", {}).get("comments", [])[:3]:
                            text = c.get("body", "").strip()
                            if text:
                                comments_list.append(text)
                        print("   💬 " + str(len(comments_list)) + " نظر")
                except:
                    print("   ⚠️  خطا در دریافت نظرات")
            
            # خلاصه ساده
            if comments_list:
                summary = "تعداد نظرات: " + str(len(comments_list))
                positive = sum(1 for c in comments_list if any(word in c.lower() for word in ["خوب", "عالی", "عالیه"]))
                negative = sum(1 for c in comments_list if any(word in c.lower() for word in ["بد", "ضعیف", "خراب"]))
                
                if positive > 0:
                    summary += " 👍" + str(positive)
                if negative > 0:
                    summary += " 👎" + str(negative)
            else:
                summary = "بدون نظر"
            
            print("   🧠 " + summary[:60] + "...")
            
            # ذخیره در دیتابیس
            cursor.execute("""
            INSERT INTO products (digikala_id, title, price, category, comments, summary, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                str(pid),
                title,
                price,
                search_keyword,
                json.dumps(comments_list, ensure_ascii=False),
                summary,
                datetime.now()
            ))
            
            saved_items += 1
            print("   💾 ذخیره شد\n")
            
            time.sleep(1)
        
        conn.commit()
        
        # 4. نمایش نتایج
        cursor.execute("SELECT COUNT(*) FROM products")
        total = cursor.fetchone()[0]
        
        print("=" * 50)
        print("🎉 عملیات کامل شد!")
        print("📊 " + str(saved_items) + "/" + str(len(items)) + " محصول ذخیره شد")
        print("💾 کل محصولات در دیتابیس: " + str(total))
        
        cursor.execute("SELECT id, title, price FROM products ORDER BY id DESC LIMIT 5")
        for row in cursor.fetchall():
            short_title = row[1]
            if len(short_title) > 30:
                short_title = short_title[:30] + "..."
            print("  " + str(row[0]) + ". " + short_title + " - " + format(row[2], ",") + " تومان")
        
        conn.close()
        
    else:
        print("❌ خطا در اتصال به دیجیکالا")

except Exception as e:
    print("❌ خطا: " + str(e))

print("\n🌐 برای اجرای API: python api.py")
print("=" * 50)
