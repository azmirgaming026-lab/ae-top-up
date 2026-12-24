import os
import secrets
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-before-deploying")
database_url = os.environ.get("DATABASE_URL", "sqlite:///ae_top_up.db")
if database_url.startswith("postgres://"):
    database_url = database_url.replace("postgres://", "postgresql://", 1)
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get("RENDER", "") == "true"

db = SQLAlchemy(app)

PACKAGES = {
    "25 Diamond": 23, "50 Diamond": 39, "115 Diamond": 79,
    "240 Diamond": 158, "355 Diamond": 237, "505 Diamond": 339,
    "610 Diamond": 400, "850 Diamond": 558, "1090 Diamond": 716,
    "1240 Diamond": 800, "1720 Diamond": 1116, "2090 Diamond": 1358,
    "2530 Diamond": 1600, "4010 Diamond": 2560, "5060 Diamond": 3200,
    "Weekly": 158, "Monthly": 790,
    "Level-6": 42, "Level-10": 75, "Level-15": 75,
    "Level-20": 75, "Level-25": 75, "Level-30": 105,
    "200 Like": 5, "440 Like": 10, "660 Like": 15,
    "1540 Like": 35, "3300 Like": 75, "6600 Like": 150,
    "13200 Like": 300
}
PAYMENTS = {"bKash": "01952130375", "Nagad": "01909666245"}

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    uid = db.Column(db.String(40), nullable=False)
    player_name = db.Column(db.String(80), nullable=True)
    package = db.Column(db.String(60), nullable=False)
    amount = db.Column(db.Integer, nullable=False)
    payment = db.Column(db.String(20), nullable=False)
    sender_number = db.Column(db.String(25), nullable=False)
    trxid = db.Column(db.String(100), nullable=False, unique=True)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

with app.app_context():
    db.create_all()

def admin_login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login"))
        return fn(*args, **kwargs)
    return wrapper

@app.get("/")
def home():
    return render_template("index.html", packages=PACKAGES, payments=PAYMENTS)

@app.post("/api/orders")
def create_order():
    data = request.get_json(silent=True) or request.form
    uid = str(data.get("uid", "")).strip()
    package = str(data.get("package", "")).strip()
    payment = str(data.get("payment", "")).strip()
    sender_number = str(data.get("sender_number", "")).strip()
    trxid = str(data.get("trxid", "")).strip().upper()
    player_name = str(data.get("player_name", "")).strip()

    if not all([uid, package, payment, sender_number, trxid]):
        return jsonify(ok=False, message="সব ঘর পূরণ করুন।"), 400
    if not uid.isdigit() or not (5 <= len(uid) <= 20):
        return jsonify(ok=False, message="সঠিক Free Fire UID দিন।"), 400
    if package not in PACKAGES:
        return jsonify(ok=False, message="প্যাকেজটি সঠিক নয়।"), 400
    if payment not in PAYMENTS:
        return jsonify(ok=False, message="পেমেন্ট পদ্ধতি সঠিক নয়।"), 400
    if len(sender_number) < 8 or len(trxid) < 4:
        return jsonify(ok=False, message="প্রেরকের নম্বর ও TrxID সঠিকভাবে দিন।"), 400

    order = Order(uid=uid, player_name=player_name[:80], package=package,
                  amount=PACKAGES[package], payment=payment,
                  sender_number=sender_number, trxid=trxid)
    try:
        db.session.add(order)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify(ok=False, message="এই TrxID আগে জমা হয়েছে অথবা সার্ভারে সমস্যা হয়েছে।"), 409

    return jsonify(ok=True, message="অর্ডার জমা হয়েছে। পেমেন্ট যাচাই না হওয়া পর্যন্ত অপেক্ষা করুন।",
                   order_id=order.id, status=order.status), 201

@app.get("/api/orders/<int:order_id>")
def order_status(order_id):
    uid = request.args.get("uid", "").strip()
    order = Order.query.filter_by(id=order_id, uid=uid).first()
    if not order:
        return jsonify(ok=False, message="অর্ডার পাওয়া যায়নি। Order ID ও UID মিলিয়ে দেখুন।"), 404
    return jsonify(ok=True, order_id=order.id, package=order.package,
                   amount=order.amount, status=order.status,
                   created_at=order.created_at.isoformat())

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        expected = os.environ.get("ADMIN_PASSWORD", "")
        supplied = request.form.get("password", "")
        if not expected:
            flash("Render Environment-এ ADMIN_PASSWORD সেট করা হয়নি।", "error")
        elif secrets.compare_digest(supplied, expected):
            session.clear()
            session["is_admin"] = True
            return redirect(url_for("admin"))
        else:
            flash("পাসওয়ার্ড সঠিক নয়।", "error")
    return render_template("login.html")

@app.get("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))

@app.get("/admin")
@admin_login_required
def admin():
    orders = Order.query.order_by(Order.id.desc()).limit(300).all()
    return render_template("admin.html", orders=orders)

@app.post("/admin/order/<int:order_id>/<status>")
@admin_login_required
def set_order_status(order_id, status):
    if status not in ("Approved", "Rejected"):
        return "Invalid status", 400
    order = db.session.get(Order, order_id)
    if not order:
        return "Order not found", 404
    order.status = status
    db.session.commit()
    flash(f"অর্ডার #{order.id} আপডেট হয়েছে: {status}", "success")
    return redirect(url_for("admin"))

@app.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"ok": True, "service": "AE TOP UP"}
    except Exception:
        return {"ok": False}, 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
