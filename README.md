# ✨ Celeste Glam — Luxury Skincare & Cosmetics E-Commerce Platform

A full-stack E-commerce web application built with **Python (Flask)**, **React**, **MySQL (3NF Relational Database)**, and an **AI Beauty Advisor** powered by Google Gemini.

---

## 🚀 Key Features
- **Full-Stack Storefront:** Interactive product catalog with category filtering (*Skincare* & *Makeup*), sub-category sorting, live search, and a dynamic shopping bag drawer.
- **Relational MySQL Database (3NF):** Normalized database architecture (`celeste_glam_db`) managing categories, products, customers, orders, order items, and audit logs.
- **Automated SQL Triggers:**
  - `trg_deduct_stock_after_order`: Automatically deducts product inventory and updates stock status upon checkout.
  - `trg_update_customer_loyalty`: Tracks customer spending and automatically upgrades customers to **VIP Glam** status at Rs. 10,000+.
  - `trg_audit_product_insert` & `trg_audit_product_delete`: Logs all product additions and deletions into `Audit_Logs`.
- **SQL Reporting View:** `Sales_Summary_View` combining 4 tables (`Orders`, `Customers`, `Order_Items`, `Products`) for instant sales analytics.
- **Ask Celeste AI Beauty Advisor:** Built-in chatbot that recommends skincare and makeup products based on skin type and customer queries.

---

## 🛠️ Tech Stack
- **Backend:** Python, Flask, Gunicorn
- **Frontend:** HTML5, CSS3, React 18, Babel
- **Database:** MySQL (`mysql-connector-python`)
- **AI Integration:** Google Gemini API (`google-generativeai`) with keyword-matching fallback

---

## 📂 Project Structure
- `app.py` — Flask REST API routes (`/api/products`, `/api/checkout`, `/chat`) and database connection
- `database.sql` — Complete 3NF MySQL schema, triggers, reporting view, and CRUD queries
- `setup_project.py` — Automated script to generate product images and populate MySQL with 34 products
- `templates/index.html` — Single-page React frontend with luxury UI
- `requirements.txt` — Python dependencies
- `Procfile` — Production server configuration (`web: gunicorn app:app`)

---

## ⚙️ How to Run Locally
1. Run `database.sql` in **MySQL Workbench** to create `celeste_glam_db`, tables, triggers, and views.
2. Install required Python packages:
   ```bash
   pip install -r requirements.txt
