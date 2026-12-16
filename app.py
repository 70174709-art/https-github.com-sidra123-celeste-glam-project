import os
import mysql.connector
from flask import Flask, jsonify, request, send_from_directory

try:
    import google.generativeai as genai
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False

app = Flask(__name__, static_folder="static")

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
if HAS_GENAI and GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="sidra37802240",          # Update if your MySQL Workbench root has a password
        database="celeste_glam_db"
    )


@app.route("/")
def home():
    return send_from_directory("templates", "index.html")


@app.route("/api/products", methods=["GET"])
def get_products():
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Products ORDER BY id ASC")
    products = cursor.fetchall()
    for p in products:
        p["price"] = float(p["price"])
    cursor.close()
    conn.close()
    return jsonify(products)


@app.route("/api/checkout", methods=["POST"])
def checkout():
    data = request.get_json() or {}
    name = data.get("customer_name", "Glam Guest").strip() or "Glam Guest"
    phone = data.get("phone", "0300-0000000").strip() or "0300-0000000"
    city = data.get("city", "Lahore").strip() or "Lahore"
    cart = data.get("cart", [])
    total = float(data.get("total", 0))

    if not cart:
        return jsonify({"error": "Your bag is empty!"}), 400

    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT customer_id FROM Customers WHERE phone = %s", (phone,))
        existing_cust = cursor.fetchone()

        if existing_cust:
            customer_id = existing_cust["customer_id"]
        else:
            cursor.execute(
                "INSERT INTO Customers (full_name, phone, city) VALUES (%s, %s, %s)",
                (name, phone, city)
            )
            customer_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO Orders (customer_id, total_amount) VALUES (%s, %s)",
            (customer_id, total)
        )
        order_id = cursor.lastrowid

        for item in cart:
            cursor.execute(
                "INSERT INTO Order_Items (order_id, product_id, quantity, price_at_purchase) VALUES (%s, %s, %s, %s)",
                (order_id, int(item["id"]), int(item["qty"]), float(item["price"]))
            )

        conn.commit()
        return jsonify({"message": "Order saved to MySQL!", "order_id": order_id})
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 500
    finally:
        cursor.close()
        conn.close()


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    user_msg = data.get("message", "").strip()
    if not user_msg:
        return jsonify({"reply": "Please ask me a skincare or makeup question!"})

    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM Products")
    products = cursor.fetchall()
    cursor.close()
    conn.close()

    catalog_text = "\n".join(
        f"- {row['name']} ({row['category']} > {row['sub_category']}) | Rs. {row['price']} | Skin: {row['skin_type']} | {row['description']}"
        for row in products
    )

    if HAS_GENAI and GEMINI_API_KEY:
        try:
            model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = (
                "You are Celeste, the luxury AI beauty advisor for Celeste Glam. "
                "Recommend 2-3 specific products from the catalog below with their exact names and prices in Rs. "
                "Keep your tone warm, chic, and helpful.\n\n"
                f"Catalog:\n{catalog_text}\n\nCustomer Question: {user_msg}"
            )
            response = model.generate_content(prompt)
            return jsonify({"reply": response.text})
        except Exception as e:
            print("Gemini API fallback triggered:", e)

    keywords = [w.lower() for w in user_msg.split() if len(w) > 2]
    matches = []
    for row in products:
        searchable = f"{row['name']} {row['category']} {row['sub_category']} {row['skin_type']} {row['description']}".lower()
        score = sum(1 for kw in keywords if kw in searchable)
        if score > 0:
            matches.append((score, row))

    matches.sort(key=lambda x: x[0], reverse=True)

    if matches:
        top_items = [m[1] for m in matches[:3]]
        suggestions = "\n".join(
            f"• {item['name']} — Rs. {int(item['price'])} ({item['skin_type']})"
            for item in top_items
        )
        reply = f"For your beauty needs, I recommend these Celeste Glam favorites:\n\n{suggestions}\n\nWould you like to add any of these to your Glam Bag?"
    else:
        reply = (
            "Welcome to Celeste Glam! Try our bestselling Simple Purifying Gel Face Wash (Rs. 1,450), "
            "Nuve Aqua Gel Sunscreen (Rs. 2,450), or 4 in 1 HD Highlighter (Rs. 2,250). "
            "Ask me about your skin type or makeup look!"
        )

    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)