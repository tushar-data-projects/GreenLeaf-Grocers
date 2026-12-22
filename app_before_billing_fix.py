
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
    conn = get_db_connection()
    products = conn.execute("SELECT * FROM products ORDER BY product_id").fetchall()
    conn.close()
    return render_template("products.html", products=products)

@app.route("/billing", methods=["GET", "POST"])
def billing():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()

    products = conn.execute(
        "SELECT * FROM products"
    ).fetchall()

    conn.close()

    return render_template("billing.html", products=products)

@app.route("/reports")
def reports():
    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template("reports.html")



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
