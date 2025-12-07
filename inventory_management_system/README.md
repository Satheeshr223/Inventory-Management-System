# Inventory Management System (Python + Flask)

A complete Inventory Management System for a small business, built as a Python internship project.

## Features

- Product management (add, edit, delete, list)
- Inventory tracking (current stock per product)
- Sales recording with automatic stock deduction
- Dashboard with key metrics:
  - Total products
  - Total revenue
  - Total units sold
  - Low stock alerts
- Reporting module:
  - Filter sales by date range
  - Total revenue and units in period
  - Top products by units sold and revenue
  - Low stock product list

## Tech Stack

- Python
- Flask (web framework)
- Flask-SQLAlchemy (ORM)
- SQLite (database)
- HTML + CSS (frontend templates)

## How to Run

1. Create and activate a virtual environment (optional but recommended):

   ```bash
   python -m venv venv
   # Windows:
   venv\Scripts\activate
   # Linux / macOS:
   source venv/bin/activate
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Initialize the database with sample data (optional):

   ```bash
   python db_init.py
   ```

4. Run the Flask app:

   ```bash
   python app.py
   ```

5. Open the app in your browser:

   - http://127.0.0.1:5000

## Project Structure

- `app.py` - main Flask application and routes
- `models.py` - database models (Product, Sale)
- `db_init.py` - script to reset and seed the database
- `templates/` - HTML templates
- `static/css/style.css` - basic styling
- `instance/inventory.db` - SQLite database file (auto-created)

You can fork this and extend with:
- Authentication (login/logout)
- Export to Excel/PDF
- REST API endpoints
- More advanced analytics dashboards
