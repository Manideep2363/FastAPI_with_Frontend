from fastapi import Depends,FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import Product  # Assuming models.py contains a Product model definition
from database import session, engine
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
)
#for tables creation 
database_models.Base.metadata.create_all(bind=engine)

@app.get("/")
def say_hello():
    return "Hello, World!" 

products = [
    Product(id=1, name="Laptop", description="high-performance", price=999.99, quantity=10),
    Product(id=2, name="Smartphone", description="latest model", price=699.99, quantity=25),
    Product(id=3, name="Headphones", description="Noise-cancellation", price=199.99, quantity=50)
]


def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()

@app.on_event("startup")
def init_db():
    db = session()   # connection object
    try:
        count = db.query(database_models.Product).count()

        if count == 0:
            for product in products:
                db.add(database_models.Product(**product.model_dump()))
            db.commit()
    finally:
        db.close()

@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):

    db_products =  db.query(database_models.Product).all()

    return db_products

@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product.id:
        return db_product
    return "Product not found"

@app.post("/products")
def add_product(product: Product,db: Session = Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product

@app.put("/products/{id}")
def update_product(id: int,product: Product,db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return "product updated"
    else:
        return "No product found"

@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product deleted successfully"
    else:
        return "Product not found" 
    