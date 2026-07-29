import json
from datetime import datetime
from pathlib import Path
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
PRODUCTS_FILE = DATA_DIR / "products.json"
LEADS_FILE = DATA_DIR / "leads.json"

app = Flask(__name__)
app.config["SECRET_KEY"] = "demo-secret-key-change-in-production"

DEMO_USER = {
    "email": "demo@auraluxpro.com",
    "password": "demo123",
    "name": "Demo Sales Manager",
}


def load_json(path, default):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(default, indent=2, ensure_ascii=False), encoding="utf-8")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def get_products():
    return load_json(PRODUCTS_FILE, [])


def get_product(slug):
    return next((p for p in get_products() if p["slug"] == slug), None)


def get_categories(products):
    return sorted({p["category"] for p in products})


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user"):
            flash("Please login with the demo account first.", "warning")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped_view


@app.context_processor
def inject_globals():
    return {
        "brand": "AURA LUX PRO",
        "year": datetime.now().year,
        "demo_user": DEMO_USER,
    }


@app.route("/")
def index():
    products = get_products()
    featured = [p for p in products if p.get("featured")][:4]
    return render_template("index.html", products=featured)


@app.route("/products")
def products():
    all_products = get_products()
    category = request.args.get("category", "All")
    keyword = request.args.get("q", "").strip().lower()

    filtered = all_products
    if category and category != "All":
        filtered = [p for p in filtered if p["category"] == category]
    if keyword:
        filtered = [
            p for p in filtered
            if keyword in p["name"].lower()
            or keyword in p["summary"].lower()
            or keyword in " ".join(p.get("tags", [])).lower()
        ]

    return render_template(
        "products.html",
        products=filtered,
        categories=get_categories(all_products),
        active_category=category,
        keyword=request.args.get("q", ""),
    )


@app.route("/product/<slug>")
def product_detail(slug):
    product = get_product(slug)
    if not product:
        return render_template("404.html"), 404
    related = [p for p in get_products() if p["category"] == product["category"] and p["slug"] != slug][:3]
    return render_template("product_detail.html", product=product, related=related)


@app.route("/projects")
def projects():
    case_studies = [
        {
            "title": "Port Security Lighting Upgrade",
            "location": "Jebel Ali Free Zone, UAE",
            "image": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1400&q=80",
            "result": "42% lower maintenance cost after replacing legacy floodlights with IP66 modular LED towers.",
            "products": "High Mast LED + Smart Controller",
        },
        {
            "title": "Solar Camp Lighting System",
            "location": "Queensland, Australia",
            "image": "https://images.unsplash.com/photo-1500534314209-a25ddb2bd429?auto=format&fit=crop&w=1400&q=80",
            "result": "Off-grid 360° safety lighting for temporary mining accommodation zones.",
            "products": "Solar Hybrid Flood Light",
        },
        {
            "title": "Industrial Yard Night Operation",
            "location": "Rotterdam, Netherlands",
            "image": "https://images.unsplash.com/photo-1494526585095-c41746248156?auto=format&fit=crop&w=1400&q=80",
            "result": "Designed a glare-controlled lighting plan for logistics loading bays and storage yards.",
            "products": "Portable Work Tower + Wall Pack",
        },
    ]
    return render_template("projects.html", case_studies=case_studies)


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        lead = {
            "id": int(datetime.now().timestamp()),
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "company": request.form.get("company", "").strip(),
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "country": request.form.get("country", "").strip(),
            "product": request.form.get("product", "").strip(),
            "quantity": request.form.get("quantity", "").strip(),
            "message": request.form.get("message", "").strip(),
            "status": "New",
        }
        leads = load_json(LEADS_FILE, [])
        leads.insert(0, lead)
        save_json(LEADS_FILE, leads)
        flash("Your demo inquiry has been submitted. The sales team will contact you soon.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html", products=get_products())


@app.route("/api/quote", methods=["POST"])
def api_quote():
    payload = request.get_json(silent=True) or {}
    lead = {
        "id": int(datetime.now().timestamp()),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "company": payload.get("company", "Demo Company"),
        "name": payload.get("name", "Demo Visitor"),
        "email": payload.get("email", "visitor@example.com"),
        "country": payload.get("country", "Unknown"),
        "product": payload.get("product", "General Inquiry"),
        "quantity": payload.get("quantity", "TBD"),
        "message": payload.get("message", "Submitted from demo API."),
        "status": "New",
    }
    leads = load_json(LEADS_FILE, [])
    leads.insert(0, lead)
    save_json(LEADS_FILE, leads)
    return jsonify({"ok": True, "lead": lead})


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        if email == DEMO_USER["email"] and password == DEMO_USER["password"]:
            session["user"] = {"email": DEMO_USER["email"], "name": DEMO_USER["name"]}
            flash("Demo login successful.", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid demo login. Use demo@auraluxpro.com / demo123", "danger")
    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    leads = load_json(LEADS_FILE, [])
    products = get_products()
    stats = {
        "leads": len(leads),
        "products": len(products),
        "countries": len({l.get("country", "") for l in leads if l.get("country")}),
        "new": len([l for l in leads if l.get("status") == "New"]),
    }
    return render_template("dashboard.html", leads=leads[:20], stats=stats)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "info")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
