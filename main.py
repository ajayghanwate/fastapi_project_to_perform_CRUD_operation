from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, Field, EmailStr, constr
from typing import List, Optional
import json

app = FastAPI(title="Bookstore API with JSON DB")

DB_FILE = "database.json"


# ------------ DATA MODEL (Single Class) ----------------
class BookstoreModel(BaseModel):
    # Books
    id: Optional[int] = None
    title: Optional[str] = None
    author: Optional[str] = None
    price: Optional[float] = Field(default=None, gt=0)
    stock: Optional[int] = Field(default=None, ge=0)
    year: Optional[int] = Field(default=None, ge=1900, le=2100)

    # Customers
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional [int]= None
    address: Optional[str] = None

    # Orders
    customer_id: Optional[int] = None
    items: Optional[List[dict]] = None
    total: Optional[float] = Field(default=None, gt=0)


# ------------ HELPER FUNCTIONS ----------------
def load_db():
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)


# ------------ CRUD for BOOKS ----------------
@app.get("/books/")
def get_books(min_price: Optional[float] = Query(None, gt=0),
              max_price: Optional[float] = Query(None, gt=0)):
    """Get all books, filter by price range (query params)."""
    db = load_db()
    books = db["books"]
    if min_price:
        books = [b for b in books if b["price"] >= min_price]
    if max_price:
        books = [b for b in books if b["price"] <= max_price]
    return books


@app.get("/books/{book_id}")
def get_book(book_id: int = Path(..., ge=1)):
    """Get book by ID (path param)."""
    db = load_db()
    for book in db["books"]:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


@app.post("/books/")
def create_book(book: BookstoreModel):
    """Add new book (required: title, author, price, stock, year)."""
    db = load_db()
    new_id = max([b["id"] for b in db["books"]], default=0) + 1
    new_book = {
        "id": new_id,
        "title": book.title,
        "author": book.author,
        "price": book.price,
        "stock": book.stock,
        "year": book.year
    }
    db["books"].append(new_book)
    save_db(db)
    return {"message": "Book added successfully", "book": new_book}


@app.put("/books/{book_id}")
def update_book(book_id: int, book: BookstoreModel):
    """Update book details by ID."""
    db = load_db()
    for b in db["books"]:
        if b["id"] == book_id:
            b.update({k: v for k, v in book.dict(exclude_unset=True).items()})
            save_db(db)
            return {"message": "Book updated", "book": b}
    raise HTTPException(status_code=404, detail="Book not found")


@app.delete("/books/{book_id}")
def delete_book(book_id: int):
    """Delete book by ID."""
    db = load_db()
    for b in db["books"]:
        if b["id"] == book_id:
            db["books"].remove(b)
            save_db(db)
            return {"message": "Book deleted"}
    raise HTTPException(status_code=404, detail="Book not found")


# ------------ CRUD for CUSTOMERS ----------------
@app.get("/customers/")
def get_customers():
    return load_db()["customers"]

@app.post("/customers/")
def create_customer(customer: BookstoreModel):
    db = load_db()
    new_id = max([c["id"] for c in db["customers"]], default=0) + 1
    new_customer = {
        "id": new_id,
        "name": customer.name,
        "email": customer.email,
        "phone": customer.phone,
        "address": customer.address
    }
    db["customers"].append(new_customer)
    save_db(db)
    return {"message": "Customer added", "customer": new_customer}


# ------------ CRUD for ORDERS ----------------
@app.get("/orders/")
def get_orders():
    return load_db()["orders"]

@app.post("/orders/")
def create_order(order: BookstoreModel):
    db = load_db()
    new_id = max([o["id"] for o in db["orders"]], default=0) + 1
    new_order = {
        "id": new_id,
        "customer_id": order.customer_id,
        "items": order.items,
        "total": order.total
    }
    db["orders"].append(new_order)
    save_db(db)
    return {"message": "Order placed", "order": new_order}
