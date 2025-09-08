from pydantic import BaseModel
from typing import List

class ProductBase(BaseModel):
    name: str
    price: float
    tax_percentage: float

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int
    class Config:
        orm_mode = True

class CustomerBase(BaseModel):
    email: str

class Customer(CustomerBase):
    id: int
    class Config:
        orm_mode = True

class PurchaseItemBase(BaseModel):
    product_id: int
    quantity: int

class PurchaseCreate(BaseModel):
    customer_email: str
    items: List[PurchaseItemBase]
    cash_paid: float

class PurchaseItem(PurchaseItemBase):
    unit_price: float
    tax_amount: float
    total_price: float
    class Config:
        orm_mode = True

class Purchase(BaseModel):
    id: int
    customer: Customer
    total_without_tax: float
    total_tax: float
    net_price: float
    cash_paid: float
    balance_returned: float
    items: List[PurchaseItem]
    class Config:
        orm_mode = True
