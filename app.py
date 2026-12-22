
from flask import Flask, render_template, request, session, redirect, url_for, flash
import sqlite3
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = "greenleaf-local-dev-key"

def get_db_connection():
    conn = sqlite3.connect("database/greenleaf.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    total_products = conn.execute(
        "SELECT COUNT(*) FROM products"
    ).fetchone()[0]

    total_stock = conn.execute(
        "SELECT COALESCE(SUM(stock_qty), 0) FROM products"
    ).fetchone()[0]

    inventory_value = conn.execute(
        "SELECT COALESCE(SUM(unit_price * stock_qty), 0) FROM products"
    ).fetchone()[0]

    total_bills = conn.execute(
        "SELECT COUNT(*) FROM sales"
    ).fetchone()[0]

    total_revenue = conn.execute(
        "SELECT COALESCE(SUM(total_amount), 0) FROM sales"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_stock=total_stock,
        inventory_value=inventory_value,
        total_bills=total_bills,
        total_revenue=total_revenue
    )

@app.route("/products")
def products():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    products = conn.execute(
        "SELECT * FROM products ORDER BY product_id"
    ).fetchall()
    conn.close()

    return render_template("products.html", products=products)


@app.route("/billing", methods=["GET", "POST"])
def billing():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    bill = None

    try:
        if request.method == "POST":
            discount_percent = float(request.form.get("discount", 0))

            if not 0 <= discount_percent <= 100:
                raise ValueError("Discount must be between 0 and 100.")

            items = []
            subtotal = 0

            products = conn.execute(
                "SELECT * FROM products"
            ).fetchall()

            for product in products:
                quantity = int(
                    request.form.get(
                        f"quantity_{product['product_id']}", 0
                    )
                )

                if quantity < 0:
                    raise ValueError("Quantity cannot be negative.")

                if quantity > product["stock_qty"]:
                    raise ValueError(
                        f"Not enough stock for {product['name']}."
                    )

                if quantity > 0:
                    price = float(product["unit_price"])
                    amount = price * quantity
                    subtotal += amount

                    items.append({
                        "product_id": product["product_id"],
                        "name": product["name"],
                        "quantity": quantity,
                        "price": price,
                        "amount": amount
                    })

            if not items:
                raise ValueError("Please select at least one product.")

            discount_amount = subtotal * discount_percent / 100
            final_total = subtotal - discount_amount

            cursor = conn.execute(
                """INSERT INTO sales
                   (sale_date, sale_time, user_id, total_amount)
                   VALUES (DATE('now', 'localtime'),
                           TIME('now', 'localtime'), ?, ?)""",
                (session["user_id"], final_total)
            )

            sale_id = cursor.lastrowid

            for item in items:
                conn.execute(
                    """INSERT INTO sale_items
                       (sale_id, product_id, quantity, price)
                       VALUES (?, ?, ?, ?)""",
                    (
                        sale_id,
                        item["product_id"],
                        item["quantity"],
                        item["price"]
                    )
                )

                conn.execute(
                    """UPDATE products
                       SET stock_qty = stock_qty - ?
                       WHERE product_id = ?""",
                    (item["quantity"], item["product_id"])
                )

            conn.commit()

            bill = {
                "sale_id": sale_id,
                "items": items,
                "total": round(subtotal, 2),
                "discount": round(discount_amount, 2),
                "final_total": round(final_total, 2)
            }

    except (ValueError, TypeError) as error:
        conn.rollback()
        flash(str(error))

    finally:
        conn.close()

    conn = get_db_connection()
    products = conn.execute(
        "SELECT * FROM products"
    ).fetchall()
    conn.close()

    return render_template(
        "billing.html",
        products=products,
        bill=bill
    )


@app.route("/reports")
def reports():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    daily_sales = conn.execute("""
        SELECT sale_date,
               COUNT(*) AS bill_count,
               SUM(total_amount) AS revenue
        FROM sales
        GROUP BY sale_date
        ORDER BY sale_date DESC
    """).fetchall()

    monthly_sales = conn.execute("""
        SELECT substr(sale_date, 1, 7) AS month,
               COUNT(*) AS bill_count,
               SUM(total_amount) AS revenue
        FROM sales
        GROUP BY month
        ORDER BY month DESC
    """).fetchall()

    top_products = conn.execute("""
        SELECT p.name,
               SUM(si.quantity) AS quantity_sold,
               SUM(si.quantity * si.price) AS revenue
        FROM sale_items si
        JOIN products p ON si.product_id = p.product_id
        GROUP BY p.product_id, p.name
        ORDER BY quantity_sold DESC
    """).fetchall()

    low_stock = conn.execute("""
        SELECT name, stock_qty, reorder_level
        FROM products
        WHERE stock_qty <= reorder_level
    """).fetchall()

    expiry_alerts = conn.execute("""
        SELECT name, expiry_date
        FROM products
        WHERE expiry_date IS NOT NULL
          AND expiry_date <= date('now', 'localtime', '+15 days')
        ORDER BY expiry_date
    """).fetchall()

    conn.close()

    return render_template(
        "reports.html",
        daily_sales=daily_sales,
        monthly_sales=monthly_sales,
        top_products=top_products,
        low_stock=low_stock,
        expiry_alerts=expiry_alerts
    )



@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.")
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))

        flash("Invalid username or password.")

    return render_template("login.html")

if __name__ == "__main__":
    app.run(debug=True)
