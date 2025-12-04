#!/usr/bin/env python3
"""
برنامه اصلی اسکرپر دیجیکالا - نسخه پایدار
"""

from app.scraper_mobile import scraper
from app.gemini_mobile import summarizer
from app.database_mobile import db
import time

def main():
    print("🤖 اسکرپر هوشمند دیجیکالا")
    print("=" * 50)
    
    # دریافت ورودی
    keyword = input("چه محصولی جستجو شود؟ (مثلا: موبایل): ") or "موبایل"
    
    try:
        count_input = input("چند محصول؟ (1-5): ") or "3"
        count = int(count_input)
        if count < 1:
            count = 1
        if count > 5:
            count = 5
    except:
        count = 3
    
    print("\n🚀 شروع عملیات...")
    print("لطفاً کمی صبر کنید...\n")
    
    # ۱. جستجوی محصولات
    all_products = scraper.search_products(keyword, count)
    
    if not all_products:
        print("❌ هیچ محصولی پیدا نشد!")
        return
    
    print("✅ " + str(len(all_products)) + " محصول برای پردازش\n")
    
    # ۲. پردازش هر محصول
    saved_count = 0
    
    for index, current_product in enumerate(all_products, 1):
        try:
            # گرفتن داده‌های محصول - اینجا مهمه!
            product_title = current_product.get("title", "بدون عنوان")
            product_id = current_product.get("product_id", "")
            product_price = current_product.get("price", 0)
            
            print("📦 [" + str(index) + "/" + str(len(all_products)) + "] " + str(product_title)[:40] + "...")
            
            # دریافت نظرات
            if product_id:
                product_comments = scraper.get_comments(product_id, 3)
                print("   💬 " + str(len(product_comments)) + " نظر دریافت شد")
            else:
                product_comments = []
                print("   ⚠️  آیدی محصول نامعتبر")
            
            # خلاصه‌سازی
            comment_summary = summarizer.summarize(product_comments)
            print("   🧠 " + str(comment_summary)[:60] + "...")
            
            # آماده‌سازی برای ذخیره
            data_to_save = {
                "product_id": product_id if product_id else "unknown_" + str(index),
                "title": str(product_title),  # حتماً string باشه
                "price": product_price,
                "category": keyword,
                "comments": product_comments,
                "summary": comment_summary
            }
            
            # ذخیره در دیتابیس
            db.save_product(data_to_save)
            saved_count += 1
            print("   💾 ذخیره شد\n")
            
        except Exception as error:
            error_msg = str(error)
            print("   ❌ خطا: " + error_msg[:50] + "...\n")
            import traceback
            traceback.print_exc()
        
        # تاخیر بین درخواست‌ها
        if index < len(all_products):
            time.sleep(1)
    
    # ۳. نمایش نتایج
    all_saved = db.get_all_products()
    
    print("=" * 50)
    print("🎉 عملیات کامل شد!")
    print("📊 " + str(saved_count) + "/" + str(len(all_products)) + " محصول ذخیره شد")
    print("💾 کل محصولات در دیتابیس: " + str(len(all_saved)))
    
    if all_saved:
        print("\n📋 آخرین محصولات:")
        show_count = min(5, len(all_saved))
        
        for i in range(show_count):
            product = all_saved[i]
            pid = product.get("id", "?")
            ptitle = product.get("title", "بدون عنوان")
            if len(ptitle) > 30:
                ptitle = ptitle[:30] + "..."
            pprice = product.get("price", 0)
            
            print("  " + str(pid) + ". " + ptitle + " - " + format(pprice, ",") + " تومان")
    
    print("\n🌐 برای مشاهده API: python api.py")
    print("=" * 50)

if __name__ == "__main__":
    main()
