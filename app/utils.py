from fastapi import BackgroundTasks
from fastapi.templating import Jinja2Templates
import smtplib
from email.mime.text import MIMEText

templates = Jinja2Templates(directory="app/templates")

def calculate_totals(db, items, cash_paid):
    total_without_tax = 0
    total_tax = 0
    results = []
    for item in items:
        product = db.query(item["product"]).first()
        qty = item["quantity"]
        unit_price = product.price
        subtotal = unit_price * qty
        tax_amt = subtotal * (product.tax_percentage / 100)
        total = subtotal + tax_amt

        total_without_tax += subtotal
        total_tax += tax_amt

        results.append({
            "product": product,
            "quantity": qty,
            "unit_price": unit_price,
            "tax_amount": tax_amt,
            "total_price": total,
        })
    net_price = total_without_tax + total_tax
    balance = cash_paid - net_price
    return total_without_tax, total_tax, net_price, balance, results

def send_email_background(background_tasks: BackgroundTasks, to_email: str, body: str):
    def _send():
        msg = MIMEText(body, "html")
        msg["Subject"] = "Invoice"
        msg["From"] = "noreply@billing.com"
        msg["To"] = to_email

        try:
            with smtplib.SMTP("localhost", 1025) as server:  # dev SMTP
                server.send_message(msg)
        except Exception as e:
            print("Email send failed:", e)

    background_tasks.add_task(_send)
