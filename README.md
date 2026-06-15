# RecoMart

RecoMart is a Flet-based desktop Retail Product Recommendation System that helps administrators manage products, customers, purchases, datasets, recommendations, analytics, and algorithm comparison using Content-Based Filtering and Collaborative Filtering.

## Overview

RecoMart provides a modern desktop interface for retail data management and intelligent product recommendations. Administrators can import the Online Retail dataset, manage business records, generate recommendations, and analyze sales performance through a clean MVC architecture.

## Key Features

- **Admin Authentication** — Secure login with MySQL-backed administrator accounts
- **Dashboard** — Real-time counts, sales overview, recent purchases, and quick actions
- **Dataset Management** — Optional manual import of Online Retail.xlsx; demo data lives in MySQL
- **Product Management** — Add, edit, delete, and search products
- **Customer Management** — Add, edit, delete, and search customers
- **Purchase Management** — Record purchases with automatic stock deduction
- **Recommendation Dashboard** — Content-Based and Collaborative Filtering
- **Analytics Dashboard** — Sales, customer, category, and recommendation insights
- **Algorithm Comparison** — Side-by-side evaluation of recommendation techniques
- **Optional Demo Data** — Sample records for quick presentations

## Technology Stack

| Layer | Technology |
|-------|------------|
| UI | [Flet](https://flet.dev/) |
| Language | Python 3.10+ |
| Architecture | MVC (Model–View–Controller) |
| Database | MySQL via SQLAlchemy + PyMySQL |
| Data Processing | pandas, openpyxl |
| Machine Learning | numpy, scikit-learn |
| Configuration | python-dotenv |

## System Architecture

```
View (Flet UI)  →  Controller  →  Model / Database
```

- **Views** handle UI and user interaction only
- **Controllers** validate input and coordinate business logic
- **Models** define database tables, dataset loading, and recommendation engines

## Folder Structure

```
RecoMart/
├── assets/RecoMart.png
├── controller/
│   ├── auth_controller.py
│   ├── product_controller.py
│   ├── customer_controller.py
│   ├── purchase_controller.py
│   ├── dataset_controller.py
│   ├── recommendation_controller.py
│   ├── dashboard_controller.py
│   ├── analytics_controller.py
│   └── algorithm_comparison_controller.py
├── model/
│   ├── database.py, config.py
│   ├── admin_model.py, product_model.py, customer_model.py
│   ├── purchase_model.py, recommendation_model.py
│   ├── dataset_loader.py, recommendation_engine.py
│   ├── demo_data_generator.py, startup_service.py
│   ├── logger.py, seed_admin.py, seed_demo_data.py
│   └── datasets/Online Retail.xlsx
├── view/
│   ├── app.py, login_view.py, dashboard_view.py
│   ├── dataset_view.py, product_view.py, customer_view.py
│   ├── purchase_view.py, recommendation_view.py
│   ├── analytics_view.py, algorithm_comparison_view.py
│   └── components/
├── .env, requirements.txt, setup_database.py, reset_database.py
├── seed_demo_data.py, main.py
├── README.md, DEMO_GUIDE.md, PROJECT_DOCUMENTATION.md
```

## Prerequisites

- Python 3.10 or newer
- pip
- MySQL Server

## Database Setup

1. Create the database:

   ```sql
   CREATE DATABASE recomart_db;
   ```

2. Configure `.env`:

   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=recomart_db
   DB_USER=root
   DB_PASSWORD=
   APP_MODE=development
   ```

   `APP_MODE` controls which dataset is used:
   - `development` (default) — lightweight mock dataset (`mock_retail_dataset.xlsx`, 20/20/100 records)
   - `production` — full Online Retail dataset (`Online Retail.xlsx`)

3. Initialize tables and default admin (first-time setup only):

   ```bash
   python setup_database.py
   ```

   To reset the database to a fresh **20/20/100** demo dataset (drops all data):

   ```bash
   python reset_database.py
   ```

## Environment Configuration

The `.env` file stores database credentials and application settings. Never commit `.env` to version control.

## Installation

```bash
cd ~/Projects/desk-dev/RecoMart
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## How to Run

```bash
python main.py
```

On launch, RecoMart shows a startup splash and checks the database.

**Default demo flow (no Excel required):**

1. If the product table is empty, the app automatically seeds **20 products, 20 customers, and 100 purchases** directly into MySQL
2. After login, the Dashboard, Analytics, and Recommendations pages show populated data immediately
3. Optional: run `python seed_demo_data.py` manually on an empty database

**Optional full dataset:**

- Open **Dataset Management** and click **Import Online Retail** to load `Online Retail.xlsx` manually (large file, not loaded at startup)

> Reset the database with `python reset_database.py` to get a fresh 20/20/100 demo dataset.

## Default Admin Account

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

## Demo Data Guide

### Quick start

```bash
python reset_database.py
python main.py
```

Expected dashboard counts after reset:

- Products: 20
- Customers: 20
- Purchases: 100

First-time setup (creates tables and admin only):

```bash
python setup_database.py
python main.py
```

### Manual seeding

```bash
python seed_demo_data.py
```

Safe to run multiple times — skips if the database already has products.

### Optional Online Retail import

1. Place `Online Retail.xlsx` in `model/datasets/`
2. Open **Dataset Management** in the app
3. Click **Import Online Retail** (manual only — never at startup)

## Recommendation Engine Guide

1. Ensure demo data exists (auto-seeded on startup or via `python seed_demo_data.py`)
2. Open **Recommendations** from the sidebar
3. **Content-Based** — Select a product, set limit, click Generate
4. **Collaborative** — Select a customer, set limit, click Generate
5. Recommendations are saved to the database automatically

## Analytics and Algorithm Comparison

- **Analytics** — View total sales, top products/customers, category breakdown, monthly trends, and recommendation stats
- **Algorithm Comparison** — Compare Content-Based vs Collaborative Filtering metrics, strengths, and use cases

## Optional Demo Data Seeding

Demo data is seeded automatically on first launch when the database is empty. You can also seed manually:

```bash
python seed_demo_data.py
```

This inserts 20 products, 20 customers, and 100 purchases directly into MySQL.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Database connection failed | Start MySQL, verify `.env` credentials, create `recomart_db` |
| Login fails | Run `python reset_database.py` or `python setup_database.py` to seed admin account |
| Blank dashboard | Run `python reset_database.py` then `python main.py`, or click **Generate Demo Data** |
| Wrong counts | Reset with `python reset_database.py` — seeding skips when products already exist |
| No recommendations | Generate demo data first, then use the Recommendations page |
| Empty analytics | Click **Generate Demo Data** on Analytics or run `python seed_demo_data.py` |
| Full Online Retail | Use **Import Online Retail** on the Dataset page (manual only) |

## Future Improvements

- Password hashing for production
- Export reports to PDF/Excel
- Advanced chart visualizations
- Real-time recommendation refresh
- Multi-admin role management

## Documentation

- [DEMO_GUIDE.md](DEMO_GUIDE.md) — Step-by-step presentation guide
- [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md) — Academic project documentation

## License

Internal / educational use — update as needed for your deployment.
