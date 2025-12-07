# db_init.py
from datetime import datetime
from app import create_app
from models import db, Product, Sale

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    p1 = Product(name="Notebook", category="Stationery", price=50.0, quantity_in_stock=100)
    p2 = Product(name="Pen", category="Stationery", price=10.0, quantity_in_stock=200)
    p3 = Product(name="USB Cable", category="Electronics", price=150.0, quantity_in_stock=50)

    db.session.add_all([p1, p2, p3])
    db.session.commit()

    s1 = Sale(product_id=p1.id, quantity=5, sale_date=datetime(2025, 1, 5), total_amount=5 * p1.price)
    s2 = Sale(product_id=p2.id, quantity=10, sale_date=datetime(2025, 1, 6), total_amount=10 * p2.price)

    p1.quantity_in_stock -= 5
    p2.quantity_in_stock -= 10

    db.session.add_all([s1, s2])
    db.session.commit()

    print("Database initialized with sample data.")
