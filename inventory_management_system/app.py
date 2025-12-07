# app.py
import os
from datetime import datetime

from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Product, Sale

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "change-this-secret-key"

    os.makedirs("instance", exist_ok=True)
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///inventory.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    @app.route("/")
    def index():
        total_products = Product.query.count()
        total_sales = db.session.query(db.func.sum(Sale.total_amount)).scalar() or 0
        total_units_sold = db.session.query(db.func.sum(Sale.quantity)).scalar() or 0

        low_stock_products = Product.query.filter(Product.quantity_in_stock <= 5).all()

        return render_template(
            "index.html",
            total_products=total_products,
            total_sales=round(total_sales, 2),
            total_units_sold=total_units_sold,
            low_stock_products=low_stock_products,
        )

    @app.route("/products")
    def products():
        all_products = Product.query.order_by(Product.name).all()
        return render_template("products.html", products=all_products)

    @app.route("/products/add", methods=["GET", "POST"])
    def add_product():
        if request.method == "POST":
            name = request.form.get("name")
            category = request.form.get("category")
            price = float(request.form.get("price") or 0)
            quantity = int(request.form.get("quantity") or 0)

            if not name or price <= 0:
                flash("Product name and price are required.")
                return redirect(url_for("add_product"))

            product = Product(
                name=name,
                category=category,
                price=price,
                quantity_in_stock=quantity,
            )
            db.session.add(product)
            db.session.commit()
            flash("Product added successfully.")
            return redirect(url_for("products"))

        return render_template("add_product.html")

    @app.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
    def edit_product(product_id):
        product = Product.query.get_or_404(product_id)

        if request.method == "POST":
            product.name = request.form.get("name")
            product.category = request.form.get("category")
            product.price = float(request.form.get("price") or 0)
            product.quantity_in_stock = int(request.form.get("quantity") or 0)

            db.session.commit()
            flash("Product updated successfully.")
            return redirect(url_for("products"))

        return render_template("edit_product.html", product=product)

    @app.route("/products/<int:product_id>/delete", methods=["POST"])
    def delete_product(product_id):
        product = Product.query.get_or_404(product_id)

        if product.sales:
            flash("Cannot delete product that has sales records.")
            return redirect(url_for("products"))

        db.session.delete(product)
        db.session.commit()
        flash("Product deleted successfully.")
        return redirect(url_for("products"))

    @app.route("/sales")
    def sales():
        all_sales = Sale.query.order_by(Sale.sale_date.desc()).all()
        return render_template("sales.html", sales=all_sales)

    @app.route("/sales/add", methods=["GET", "POST"])
    def add_sale():
        products = Product.query.order_by(Product.name).all()

        if request.method == "POST":
            product_id = int(request.form.get("product_id"))
            quantity = int(request.form.get("quantity") or 0)
            sale_date_str = request.form.get("sale_date")

            product = Product.query.get_or_404(product_id)

            if quantity <= 0:
                flash("Quantity must be greater than zero.")
                return redirect(url_for("add_sale"))

            if quantity > product.quantity_in_stock:
                flash("Not enough stock for this sale.")
                return redirect(url_for("add_sale"))

            if sale_date_str:
                sale_date = datetime.strptime(sale_date_str, "%Y-%m-%d")
            else:
                sale_date = datetime.utcnow()

            total_amount = product.price * quantity

            sale = Sale(
                product_id=product.id,
                quantity=quantity,
                sale_date=sale_date,
                total_amount=total_amount,
            )

            product.quantity_in_stock -= quantity

            db.session.add(sale)
            db.session.commit()
            flash("Sale recorded successfully.")
            return redirect(url_for("sales"))

        return render_template("add_sale.html", products=products)

    @app.route("/reports", methods=["GET", "POST"])
    def reports():
        start_date = None
        end_date = None

        query = Sale.query

        if request.method == "POST":
            start_date_str = request.form.get("start_date")
            end_date_str = request.form.get("end_date")

            if start_date_str:
                start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
                query = query.filter(Sale.sale_date >= start_date)

            if end_date_str:
                end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
                query = query.filter(Sale.sale_date <= end_date)

        sales_filtered = query.order_by(Sale.sale_date.desc()).all()

        total_revenue = sum(s.total_amount for s in sales_filtered)
        total_units = sum(s.quantity for s in sales_filtered)

        from sqlalchemy import func

        top_products = (
            db.session.query(
                Product.name,
                func.sum(Sale.quantity).label("units_sold"),
                func.sum(Sale.total_amount).label("revenue"),
            )
            .join(Sale.product)
            .filter(Sale.id.in_([s.id for s in sales_filtered]) if sales_filtered else True)
            .group_by(Product.id)
            .order_by(func.sum(Sale.quantity).desc())
            .all()
        )

        low_stock_products = Product.query.filter(Product.quantity_in_stock <= 5).all()

        return render_template(
            "reports.html",
            sales=sales_filtered,
            total_revenue=round(total_revenue, 2),
            total_units=total_units,
            top_products=top_products,
            low_stock_products=low_stock_products,
            start_date=start_date,
            end_date=end_date,
        )

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
    app.run(debug=True)
