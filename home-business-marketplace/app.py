import os
import sqlite3
from functools import wraps

from flask import (Flask, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "marketplace.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-in-production")


# ---------- Database helpers ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH) as f:
        db.executescript(f.read())
    db.commit()
    db.close()


# ---------- Auth helpers ----------
def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in first.")
                return redirect(url_for("login"))
            if role and session.get("role") != role:
                flash(f"Only {role}s can access that page.")
                return redirect(url_for("index"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


# ---------- Routes ----------
@app.route("/")
def index():
    q = request.args.get("q", "").strip()
    db = get_db()
    if q:
        like = f"%{q}%"
        products = db.execute(
            """SELECT p.*, u.name AS seller_name, u.city FROM products p
               JOIN users u ON u.id = p.seller_id
               WHERE p.name LIKE ? OR p.description LIKE ? OR p.category LIKE ?
               ORDER BY p.created_at DESC""",
            (like, like, like),
        ).fetchall()
    else:
        products = db.execute(
            """SELECT p.*, u.name AS seller_name, u.city FROM products p
               JOIN users u ON u.id = p.seller_id
               ORDER BY p.created_at DESC"""
        ).fetchall()
    return render_template("index.html", products=products, q=q)


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        role = request.form["role"]
        city = request.form.get("city", "").strip()

        if not (name and email and password) or role not in ("seller", "buyer"):
            flash("Please fill in all fields.")
            return render_template("signup.html")

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (name, email, password_hash, role, city) VALUES (?, ?, ?, ?, ?)",
                (name, email, generate_password_hash(password), role, city),
            )
            db.commit()
        except sqlite3.IntegrityError:
            flash("That email is already registered.")
            return render_template("signup.html")
        flash("Account created. Please log in.")
        return redirect(url_for("login"))
    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = get_db().execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]
            return redirect(url_for("index"))
        flash("Wrong email or password.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/products/add", methods=["GET", "POST"])
@login_required(role="seller")
def add_product():
    if request.method == "POST":
        name = request.form["name"].strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "").strip()
        try:
            price = float(request.form["price"])
        except ValueError:
            flash("Price must be a number.")
            return render_template("add_product.html")
        if not name or price <= 0:
            flash("Enter a product name and a valid price.")
            return render_template("add_product.html")

        db = get_db()
        db.execute(
            "INSERT INTO products (seller_id, name, description, price, category) VALUES (?, ?, ?, ?, ?)",
            (session["user_id"], name, description, price, category),
        )
        db.commit()
        flash("Product added.")
        return redirect(url_for("my_products"))
    return render_template("add_product.html")


@app.route("/my-products")
@login_required(role="seller")
def my_products():
    products = get_db().execute(
        "SELECT * FROM products WHERE seller_id = ? ORDER BY created_at DESC",
        (session["user_id"],),
    ).fetchall()
    return render_template("my_products.html", products=products)


@app.route("/order/<int:product_id>", methods=["POST"])
@login_required(role="buyer")
def place_order(product_id):
    db = get_db()
    product = db.execute("SELECT id FROM products WHERE id = ?", (product_id,)).fetchone()
    if not product:
        flash("Product not found.")
        return redirect(url_for("index"))
    try:
        quantity = max(1, int(request.form.get("quantity", 1)))
    except ValueError:
        quantity = 1
    db.execute(
        "INSERT INTO orders (product_id, buyer_id, quantity) VALUES (?, ?, ?)",
        (product_id, session["user_id"], quantity),
    )
    db.commit()
    flash("Order placed!")
    return redirect(url_for("my_orders"))


@app.route("/my-orders")
@login_required(role="buyer")
def my_orders():
    orders = get_db().execute(
        """SELECT o.*, p.name AS product_name, p.price, u.name AS seller_name
           FROM orders o
           JOIN products p ON p.id = o.product_id
           JOIN users u ON u.id = p.seller_id
           WHERE o.buyer_id = ? ORDER BY o.created_at DESC""",
        (session["user_id"],),
    ).fetchall()
    return render_template("my_orders.html", orders=orders)


@app.route("/seller-orders")
@login_required(role="seller")
def seller_orders():
    orders = get_db().execute(
        """SELECT o.*, p.name AS product_name, p.price, u.name AS buyer_name
           FROM orders o
           JOIN products p ON p.id = o.product_id
           JOIN users u ON u.id = o.buyer_id
           WHERE p.seller_id = ? ORDER BY o.created_at DESC""",
        (session["user_id"],),
    ).fetchall()
    return render_template("seller_orders.html", orders=orders)


# ---------- AI feature ----------
@app.route("/api/generate-description", methods=["POST"])
@login_required(role="seller")
def generate_description():
    """Turn a product name + a few keywords into a short, friendly listing."""
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    keywords = (data.get("keywords") or "").strip()
    if not name:
        return jsonify(error="Enter a product name first."), 400

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return jsonify(error="ANTHROPIC_API_KEY is not set. Add it to your .env file."), 500

    try:
        import anthropic

        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model=os.environ.get("CLAUDE_MODEL", "claude-sonnet-4-5"),
            max_tokens=300,
            messages=[{
                "role": "user",
                "content": (
                    "Write a warm, simple product description (max 60 words) for a "
                    "home-made product sold by a small women-run business in India. "
                    "No emojis, no hashtags. Return only the description.\n\n"
                    f"Product: {name}\nDetails: {keywords or 'none'}"
                ),
            }],
        )
        return jsonify(description=message.content[0].text.strip())
    except Exception as exc:  # keep the demo from crashing
        return jsonify(error=f"AI request failed: {exc}"), 500


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
