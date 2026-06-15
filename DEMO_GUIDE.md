# RecoMart Demo Guide

This guide walks you through demonstrating RecoMart for presentations, defense, or client demos.

## Before You Start

```bash
cd ~/Projects/desk-dev/RecoMart
source .venv/bin/activate
pip install -r requirements.txt
python reset_database.py
python main.py
```

**Login:** `admin` / `admin123`

On first launch with an empty database, RecoMart automatically seeds demo data directly into MySQL:

- 20 products
- 20 customers
- 100 purchases

No Excel file is required for demos.

Optional manual seed:

```bash
python seed_demo_data.py
```

To load the full Online Retail dataset later, use **Import Online Retail** on the Dataset Management page.

---

## Demo Flow

### 1. Open the Application

Launch with `python main.py`. A brief startup splash checks the database and seeds demo data if needed, then shows the login screen.

### 2. Login as Admin

Enter username `admin` and password `admin123`. Click **Sign In**.

### 3. Show Dashboard Overview

Highlight:
- Summary cards: 20 products, 20 customers, 100 purchases, total sales
- Recent Purchases and Top Products / Top Customers tables
- Demo Data Status card

If the dashboard is empty, click **Generate Demo Data**.

### 4. Product, Customer, and Purchase Management

Navigate to **Products**, **Customers**, and **Purchases** — all tables should be populated. Empty pages show **No Records Available** with a **Generate Demo Data** button.

### 5. Generate Recommendations

Open **Recommendations**:
- **Content-Based** — Select a product (e.g. Wireless Mouse), generate recommendations
- **Collaborative** — Select a customer (e.g. Customer 1004), generate recommendations

### 6. Analytics and Algorithm Comparison

- **Analytics** — Sales totals, top products/customers, trends
- **Algorithm Comparison** — Content-Based vs Collaborative Filtering

### 7. Optional Full Dataset

Open **Dataset Management** → **Import Online Retail** to load the large Excel file manually (not recommended during live demos).

---

## Capstone Talking Points

> RecoMart seeds realistic demo data directly into MySQL for fast, reliable capstone demonstrations without waiting for Excel imports.

> Content-Based and Collaborative Filtering generate personalized product recommendations from purchase history.

> MVC architecture separates UI, business logic, and data layers.

---

## FAQ

**Q: What data is used in demos?**
A: 20 products, 20 customers, and 100 purchases stored in MySQL. Seeded automatically on first launch.

**Q: Can I use the full Online Retail dataset?**
A: Yes. Click **Import Online Retail** on the Dataset page. This is manual only — never loaded at startup.

**Q: How do I reset demo data?**
A: Run `python reset_database.py` — drops all tables, recreates schema, seeds admin, and loads 20/20/100 demo data.

**Q: Why does the dashboard show large counts instead of 20/20/100?**
A: The database still contains a previous import. Reset with `python reset_database.py`.
