## Project Overview

This is a mini billing system built using FastAPI and PostgreSQL.
Features implemented:

Add & list products

Generate customer bills (with tax & balance calculation)

View all purchases by customer

Async invoice email sending (background task)

UI integration using Jinja2 templates (basic billing form + invoice page)

API docs via Swagger UI


## Tech Stack

Backend: FastAPI (Python 3.10+)

Database: PostgreSQL 16 (SQLAlchemy ORM)

Templates: Jinja2

Email: SMTP (debug server for local testing)


## Setup Instructions
## 1. Clone Repository
git clone https://github.com/SivaprakashamB/billing_system_fastapi.git
cd billing_system_fastapi

## 2. Create Virtual Environment
python -m venv venv
venv\Scripts\activate

## 3. Install Dependencies
pip install -r requirements.txt

## 4. Configure Database

Create a PostgreSQL database (v16).
Update app/database.py connection string:

SQLALCHEMY_DATABASE_URL = "postgresql://username:password@localhost:5432/billing_db"

## 5. Run Server
uvicorn main:app --reload

## 6. Access Application

Swagger Docs → http://127.0.0.1:8000/docs

Billing Form (UI) → http://127.0.0.1:8000/billing_page

## Seeding Products

Use Swagger UI (POST /api/products/) to add products:

{
  "name": "Apple",
  "price": 50,
  "tax_percentage": 5
}


Repeat for other products (Banana, Milk Packet, Shampoo, Rice Bag 10kg).
Check with GET /api/products/.

## Billing Flow

Go to /billing_page or use POST /api/billing/.

Example billing request:

{
  "customer_email": "test@example.com",
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 3, "quantity": 1 }
  ],
  "cash_paid": 500
}


System calculates totals, tax, balance.

Invoice displayed in UI + stored in DB.

Email with invoice sent asynchronously.

## Email Setup

By default, email is sent via local debug server.
Run this in another terminal to capture emails:

python -m smtpd -c DebuggingServer -n localhost:1025


All emails will print in terminal.

## Testing

Products → /api/products/

Create Bill → /api/billing/

View Purchases → /api/purchases/{email}

UI → /billing_page

