# RecoMart — Project Documentation

## Project Title

**RecoMart: A Flet-Based Desktop Retail Product Recommendation System**

---

## System Description

RecoMart is a desktop application designed for retail administrators to manage products, customers, and purchase transactions while generating intelligent product recommendations. The system imports and processes the Online Retail dataset, stores records in a MySQL database, and applies machine learning techniques — Content-Based Filtering and Collaborative Filtering — to suggest relevant products.

The application is built using Python with the Flet framework for the user interface, following the Model-View-Controller (MVC) architectural pattern for maintainability and scalability.

---

## Objectives

1. Develop a modern desktop application for retail data management
2. Implement secure administrator authentication
3. Enable dataset import from the Online Retail Excel file
4. Provide CRUD operations for products, customers, and purchases
5. Implement Content-Based Filtering using product attributes and cosine similarity
6. Implement Collaborative Filtering using customer purchase behavior
7. Display analytics for sales, customers, and recommendations
8. Compare recommendation algorithms with clear metrics and guidance
9. Maintain clean MVC architecture throughout development

---

## Scope and Limitation

### In Scope

- Administrator login and session management
- Product, customer, and purchase management
- Dataset loading, cleaning, and database import
- Content-Based and Collaborative recommendation engines
- Analytics dashboard and algorithm comparison
- Desktop UI with consistent branding

### Limitations

- Single administrator role (no multi-role access control)
- Passwords stored as plain text in development mode
- No real-time external API integration
- Recommendation engines use in-database data only
- Full dataset import may require significant time (~400k purchase records)
- Chart visualizations use tables instead of graphical charts for compatibility

---

## Users of the System

| User | Description |
|------|-------------|
| **Administrator** | Primary user who logs in, manages data, generates recommendations, and views analytics |
| **Presenter / Developer** | Uses demo data and documentation for demonstrations and testing |

---

## System Modules

| Module | Description |
|--------|-------------|
| Authentication | Admin login via MySQL credentials |
| Dashboard | Overview with counts, sales, recent activity, quick actions |
| Dataset Management | Load, clean, preview, and import Online Retail data |
| Product Management | CRUD operations for product catalog |
| Customer Management | CRUD operations for customer records |
| Purchase Management | Record sales with stock deduction |
| Recommendations | Content-Based and Collaborative Filtering |
| Analytics | Sales, customer, category, and recommendation insights |
| Algorithm Comparison | Evaluate and compare recommendation approaches |

---

## Recommendation Techniques

### Content-Based Filtering

- Uses product attributes: category, brand, unit price, rating
- Applies TF-IDF vectorization on text features
- Computes cosine similarity between products
- Recommends products most similar to a selected product
- Works with limited purchase history

### Collaborative Filtering

- Builds a customer-product interaction matrix from purchases
- Uses purchase quantity as interaction strength
- Computes cosine similarity between customers
- Recommends products purchased by similar customers
- Requires sufficient transaction data for best results

---

## System Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────────┐
│   View      │ ──► │  Controller  │ ──► │  Model / Database   │
│  (Flet UI)  │     │  (Business)  │     │  (SQLAlchemy/MySQL) │
└─────────────┘     └──────────────┘     └─────────────────────┘
```

**Layers:**

- **View** — Flet screens and reusable UI components
- **Controller** — Request handling, validation, response formatting
- **Model** — ORM entities, dataset loader, recommendation engine

---

## Database Tables

| Table | Purpose |
|-------|---------|
| `admins` | Administrator accounts |
| `products` | Product catalog |
| `customers` | Customer records |
| `purchases` | Sales transactions |
| `recommendations` | Generated recommendation results |

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Programming Language | Python 3.10+ |
| Desktop UI | Flet |
| Database | MySQL |
| ORM | SQLAlchemy |
| DB Driver | PyMySQL |
| Data Processing | pandas, openpyxl |
| Machine Learning | numpy, scikit-learn |
| Configuration | python-dotenv |

---

## Development Tools

- **IDE** — Cursor / VS Code
- **Version Control** — Git
- **Package Manager** — pip
- **Virtual Environment** — venv
- **Database Server** — MySQL / MariaDB

---

## Conclusion

RecoMart successfully demonstrates a complete retail recommendation system using modern Python desktop development practices. The MVC architecture ensures separation of concerns, making the system maintainable and extensible. Content-Based and Collaborative Filtering provide complementary recommendation strategies, while analytics and algorithm comparison help administrators make informed decisions about which approach to use.

The system is suitable for academic submission, portfolio demonstration, and as a foundation for future enhancements such as production-grade security, advanced visualizations, and expanded recommendation algorithms.
