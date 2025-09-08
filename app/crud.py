from sqlalchemy.orm import Session
from . import models, schemas

def get_or_create_customer(db: Session, email: str):
    customer = db.query(models.Customer).filter_by(email=email).first()
    if not customer:
        customer = models.Customer(email=email)
        db.add(customer)
        db.commit()
        db.refresh(customer)
    return customer

def create_product(db: Session, product: schemas.ProductCreate):
    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def list_products(db: Session):
    return db.query(models.Product).all()
