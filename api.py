from flask import Flask, jsonify
from app.database_mobile import db

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <html dir="rtl">
    <head><title>API اسکرپر</title></head>
    <body>
        <h1>🤖 API اسکرپر دیجیکالا</h1>
        <p>برای موبایل - ساده و سریع</p>
        <ul>
            <li><a href="/api/products">/api/products</a> - لیست محصولات</li>
            <li><a href="/api/product/1">/api/product/1</a> - محصول اول</li>
            <li><a href="/api/health">/api/health</a> - وضعیت</li>
        </ul>
    </body>
    </html>
    """

@app.route("/api/products")
def get_products():
    products = db.get_all_products()
    return jsonify({
        "success": True,
        "count": len(products),
        "products": products
    })

@app.route("/api/product/<int:product_id>")
def get_product(product_id):
    product = db.get_product(product_id)
    if product:
        return jsonify({"success": True, "product": product})
    else:
        return jsonify({"success": False, "error": "پیدا نشد"}), 404

@app.route("/api/health")
def health():
    return jsonify({
        "status": "healthy",
        "service": "Digikala Scraper",
        "version": "1.0"
    })

if __name__ == "__main__":
    print("🌐 سرور API در حال اجرا...")
    print("📡 آدرس: http://localhost:5000")
    app.run(host="0.0.0.0", port=5000)
