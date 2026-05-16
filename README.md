# Online Food Ordering System

## Project Description
This is a full-stack Python Flask web application for an online food ordering system. It manages customers, restaurants, menu items, orders, order items, and payments.

## Technology Stack
- Python 3
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML5, CSS3, Bootstrap
- Jinja2 templates

## Installation
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Database Setup
The app creates the SQLite database automatically when it starts.

Manual setup:
```bash
flask --app app init-db
```

The final 3NF SQL schema is in `schema.sql`.

## Usage
```bash
python app.py
```
Then open:
```text
http://127.0.0.1:5000
```

Click **Insert Sample Data** on the dashboard to load sample customers, restaurants, and menu items.

## Features
- Multi-table CRUD for customers, restaurants, menu items, and orders
- Relationship management between customers and orders
- Restaurant to menu item relationship
- Orders to order items relationship
- Payment transaction logic
- Server-side validation
- Summary dashboard using COUNT, SUM, and AVG
