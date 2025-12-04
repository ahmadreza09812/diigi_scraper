import requests
import time

class Scraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Android)"
        })
    
    def search_products(self, keyword="موبایل", count=3):
        print("🔍 جستجوی " + keyword + "...")
        product_list = []
        
        try:
            url = "https://api.digikala.com/v1/search/"
            params = {
                "q": keyword,
                "page": 1,
                "size": count
            }
            
            response = self.session.get(url, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                
                # گرفتن لیست محصولات
                items = data.get("data", {}).get("products", [])
                
                for item in items[:count]:
                    # گرفتن آیدی محصول
                    pid = item.get("id")
                    
                    # گرفتن عنوان - اینجا مهمه!
                    ptitle = item.get("title_fa", "")
                    if not ptitle:
                        ptitle = item.get("title", "")
                    if not ptitle:
                        ptitle = "بدون عنوان"
                    
                    # گرفتن قیمت
                    pprice = 0
                    try:
                        price_data = item.get("default_variant", {}).get("price", {})
                        pprice = price_data.get("selling_price", 0)
                    except:
                        pprice = 0
                    
                    if pid:
                        product_info = {
                            "product_id": str(pid),
                            "title": str(ptitle),
                            "price": int(pprice),
                            "url": "https://digikala.com/product/dkp-" + str(pid) + "/"
                        }
                        product_list.append(product_info)
                
                print("✅ " + str(len(product_list)) + " محصول پیدا شد")
                return product_list
                
        except Exception as e:
            print("❌ خطا در جستجو: " + str(e))
        
        return product_list
    
    def get_comments(self, product_id, count=3):
        comment_list = []
        
        try:
            url = "https://api.digikala.com/v1/product/" + str(product_id) + "/comments/"
            params = {
                "page": 1,
                "count": count
            }
            
            response = self.session.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                for item in data.get("data", {}).get("comments", [])[:count]:
                    text = item.get("body", "").strip()
                    if text and len(text) > 5:
                        comment_list.append(text)
                
        except Exception as e:
            print("⚠️  خطا در دریافت نظرات: " + str(e))
        
        return comment_list

# ایجاد نمونه از کلاس
scraper = Scraper()
