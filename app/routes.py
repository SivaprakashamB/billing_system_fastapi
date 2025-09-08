from fastapi import APIRouter, Depends, BackgroundTasks, Request
from sqlalchemy.orm import Session
from . import crud, models, schemas, database, utils

router = APIRouter()


@router.post("/products/", response_model=schemas.Product)
def create_product(product: schemas.ProductCreate, db: Session = Depends(database.get_db)):
    return crud.create_product(db, product)


@router.get("/products/", response_model=list[schemas.Product])
def list_products(db: Session = Depends(database.get_db)):
    return crud.list_products(db)


@router.post("/billing/", response_model=schemas.Purchase)
def create_purchase(purchase: schemas.PurchaseCreate, background_tasks: BackgroundTasks,
                    db: Session = Depends(database.get_db)):
    customer = crud.get_or_create_customer(db, purchase.customer_email)

    total_without_tax = 0
    total_tax = 0
    net_price = 0

    new_purchase = models.Purchase(
        customer_id=customer.id,
        total_without_tax=0,
        total_tax=0,
        net_price=0,
        cash_paid=purchase.cash_paid,
        balance_returned=0
    )
    db.add(new_purchase)
    db.commit()
    db.refresh(new_purchase)

    for item in purchase.items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product:
            continue
        qty = item.quantity
        subtotal = product.price * qty
        tax_amt = subtotal * (product.tax_percentage / 100)
        total = subtotal + tax_amt

        total_without_tax += subtotal
        total_tax += tax_amt
        net_price += total

        db_item = models.PurchaseItem(
            purchase_id=new_purchase.id,
            product_id=product.id,
            quantity=qty,
            unit_price=product.price,
            tax_amount=tax_amt,
            total_price=total,
        )
        db.add(db_item)

    balance = purchase.cash_paid - net_price
    new_purchase.total_without_tax = total_without_tax
    new_purchase.total_tax = total_tax
    new_purchase.net_price = net_price
    new_purchase.balance_returned = balance
    db.commit()
    db.refresh(new_purchase)

    # Async email
    html_invoice = f"<h2>Invoice #{new_purchase.id}</h2><p>Total: {net_price}</p><p>Balance: {balance}</p>"
    utils.send_email_background(background_tasks, purchase.customer_email, html_invoice)

    return new_purchase


@router.get("/purchases/{customer_email}", response_model=list[schemas.Purchase])
def get_purchases(customer_email: str, db: Session = Depends(database.get_db)):
    customer = db.query(models.Customer).filter_by(email=customer_email).first()
    if not customer:
        return []
    return customer.purchases
