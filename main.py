from fastapi import FastAPI, Request, Depends, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from app.database import get_db, engine
import app.models as models
import app.crud as crud
from app.routes import router
from fastapi import BackgroundTasks
from app import utils

# Create DB tables
models.Base.metadata.create_all(bind=engine)

# FastAPI app
app = FastAPI(title="Billing System - FastAPI")

# include API routes
app.include_router(router, prefix="/api")

# Jinja2 templates
templates = Jinja2Templates(directory="app/templates")

# UI: Billing form page
@app.get("/billing_page", response_class=HTMLResponse)
async def billing_page(request: Request, db: Session = Depends(get_db)):
    products = crud.list_products(db)
    return templates.TemplateResponse("billing.html", {"request": request, "products": products})

# UI: Handle form submit
@app.post("/billing_page", response_class=HTMLResponse)
async def generate_bill(
    request: Request,
    customer_email: str = Form(...),
    product_id: int = Form(...),
    quantity: int = Form(...),
    cash_paid: float = Form(...),
    db: Session = Depends(get_db),
    background_tasks: BackgroundTasks = None,
):
    customer = crud.get_or_create_customer(db, customer_email)
    product = db.query(models.Product).filter(models.Product.id == product_id).first()

    if not product:
        return templates.TemplateResponse("billing.html", {
            "request": request,
            "error": "Invalid product selected",
            "products": crud.list_products(db)
        })

    # Totals
    total = product.price * quantity
    tax = (product.tax_percentage / 100) * total
    net_price = total + tax
    balance = cash_paid - net_price

    purchase = models.Purchase(
        customer_id=customer.id,
        total_without_tax=total,
        total_tax=tax,
        net_price=net_price,
        cash_paid=cash_paid,
        balance_returned=balance,
    )
    db.add(purchase)
    db.commit()
    db.refresh(purchase)

    purchase_item = models.PurchaseItem(
        purchase_id=purchase.id,
        product_id=product.id,
        quantity=quantity,
        unit_price=product.price,
        tax_amount=tax,
        total_price=net_price,
    )
    db.add(purchase_item)
    db.commit()
    html_invoice = f"<h2>Invoice #{purchase_item.id}</h2><p>Total: {net_price}</p><p>Balance: {balance}</p>"

    # 4. Send email in background
    utils.send_email_background(background_tasks, customer_email, html_invoice)

    return templates.TemplateResponse("invoice.html", {
        "request": request,
        "purchase": purchase,
        "product": product,
        "quantity": quantity,
        "balance": balance
    })
