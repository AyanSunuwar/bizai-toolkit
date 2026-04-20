# ============================================================
# app.py — Small Business AI Toolkit Platform
# Flask backend: routes, auth, SQLite DB, and AI logic
# ============================================================

from flask import (
    Flask, render_template, request, redirect,
    url_for, session, jsonify, flash
)
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, random, datetime, os, textwrap

app = Flask(__name__)
app.secret_key = "bizai_secret_key_change_in_prod"   # Change before deploying!

DATABASE = "bizai.db"

# ─────────────────────────── DB helpers ───────────────────────────

def get_db():
    """Open a database connection for the current request."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row   # lets us access columns by name
    return conn

def init_db():
    """Create tables if they don't exist yet."""
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id       INTEGER PRIMARY KEY AUTOINCREMENT,
                name     TEXT    NOT NULL,
                email    TEXT    NOT NULL UNIQUE,
                password TEXT    NOT NULL,
                created  TEXT    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tool_logs (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL,
                tool      TEXT    NOT NULL,
                input     TEXT,
                output    TEXT,
                timestamp TEXT    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS expenses (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL,
                label     TEXT    NOT NULL,
                amount    REAL    NOT NULL,
                category  TEXT,
                timestamp TEXT    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id   INTEGER NOT NULL,
                title     TEXT    NOT NULL,
                done      INTEGER DEFAULT 0,
                created   TEXT    DEFAULT CURRENT_TIMESTAMP
            );
        """)

# ─────────────────────────── Auth helpers ───────────────────────────

def login_required(f):
    """Decorator: redirect to login if user is not in session."""
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper

def current_user():
    """Return the logged-in user row, or None."""
    if "user_id" not in session:
        return None
    with get_db() as conn:
        return conn.execute(
            "SELECT * FROM users WHERE id = ?", (session["user_id"],)
        ).fetchone()

# ─────────────────────────── AI mock logic ───────────────────────────

def generate_content(business_type: str, goal: str, tone: str) -> str:
    """
    Mock AI content generator.
    In production, swap the body for an OpenAI / Gemini API call.
    """
    hooks = [
        f"🚀 Ready to transform your {business_type}?",
        f"💡 The secret behind successful {business_type} owners…",
        f"📈 How we helped {business_type} businesses grow 3× in 90 days.",
        f"✅ Stop guessing. Start growing your {business_type} today.",
    ]
    ctas = [
        "DM us now and get a FREE consultation!",
        "Click the link in bio to get started.",
        "Comment 'YES' and we'll send you the guide!",
        "Limited spots available — book yours today!",
    ]
    emojis = {"professional": "💼", "casual": "😊", "energetic": "⚡", "friendly": "🤝"}
    e = emojis.get(tone, "✨")
    hook = random.choice(hooks)
    cta  = random.choice(ctas)
    body = (
        f"Running a {business_type} comes with challenges — {goal} shouldn't be one of them. "
        f"We've helped hundreds of small businesses achieve their goals faster with smart tools and strategies. "
        f"{e} Whether you're just starting out or looking to scale, we have the solution for you."
    )
    hashtags = f"#{business_type.replace(' ', '')} #SmallBusiness #AITools #GrowthHacking #Entrepreneur"
    return f"{hook}\n\n{body}\n\n{cta}\n\n{hashtags}"

def generate_bio(name: str, business: str, specialty: str, years: str) -> str:
    """Mock business bio / about-section generator."""
    intros = [
        f"Meet {name} — the founder behind {business}.",
        f"{name} started {business} with one clear mission:",
        f"With {years} years of experience, {name} built {business} from the ground up.",
    ]
    return (
        f"{random.choice(intros)} "
        f"Specialising in {specialty}, {business} has earned a reputation for quality, "
        f"reliability, and results that speak for themselves. "
        f"Over {years} years in the industry, {name} has helped hundreds of clients "
        f"achieve their goals — and the journey is just beginning. "
        f"Whether you're a first-time customer or a long-term partner, "
        f"you'll always receive the personal attention your business deserves.\n\n"
        f"📍 Ready to work together? Get in touch today."
    )

def generate_ideas(industry: str, budget: str, skills: str) -> list:
    """Return a list of business idea dicts."""
    ideas_pool = {
        "retail": [
            ("Curated Gift Box Subscription", "Low startup costs; recurring revenue; easy to market on social media.", "Medium"),
            ("Niche Online Store", "Sell specialised products (e.g., eco-friendly, handmade) via Shopify.", "Low"),
            ("Pop-up Shop Network", "Rotate physical locations to test markets with minimal rent.", "Medium"),
        ],
        "food": [
            ("Meal-Prep Delivery Service", "Weekly subscription boxes with pre-portioned ingredients.", "Medium"),
            ("Ghost Kitchen / Cloud Restaurant", "Deliver-only concept; no dine-in overhead.", "Medium"),
            ("Cooking Class (Online & Local)", "Monetise culinary skills via Zoom or community centres.", "Low"),
        ],
        "tech": [
            ("AI Chatbot Setup Agency", "Help local businesses install AI customer-service bots.", "Low"),
            ("Social Media Management", "Manage accounts for SMEs using scheduling + AI tools.", "Low"),
            ("No-Code App Builder for SMEs", "Build simple apps using Bubble / Glide; charge monthly retainer.", "Low"),
        ],
        "services": [
            ("Virtual Assistant Agency", "Offer admin, inbox, and calendar management remotely.", "Low"),
            ("Digital Marketing Freelancing", "SEO, ads, email campaigns for local businesses.", "Low"),
            ("Business Coaching / Consulting", "Package expertise into group programmes or 1-on-1 sessions.", "Low"),
        ],
    }
    pool = ideas_pool.get(industry.lower(), ideas_pool["services"])
    result = []
    for title, desc, diff in pool:
        result.append({"title": title, "description": desc, "difficulty": diff})
    return result

# ─────────────────────────── Public routes ───────────────────────────

@app.route("/")
def index():
    user = current_user()
    return render_template("index.html", user=user)

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("signup"))

        hashed = generate_password_hash(password)
        try:
            with get_db() as conn:
                conn.execute(
                    "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                    (name, email, hashed)
                )
            flash("Account created! Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email already registered.", "error")
            return redirect(url_for("signup"))

    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as conn:
            user = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            flash(f"Welcome back, {user['name']}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You've been logged out.", "info")
    return redirect(url_for("index"))

# ─────────────────────────── Dashboard ───────────────────────────

@app.route("/dashboard")
@login_required
def dashboard():
    uid = session["user_id"]
    with get_db() as conn:
        # Analytics counters
        tool_counts = conn.execute(
            "SELECT tool, COUNT(*) as cnt FROM tool_logs WHERE user_id=? GROUP BY tool",
            (uid,)
        ).fetchall()
        total_uses   = sum(r["cnt"] for r in tool_counts)
        expense_sum  = conn.execute(
            "SELECT COALESCE(SUM(amount),0) as s FROM expenses WHERE user_id=?", (uid,)
        ).fetchone()["s"]
        tasks_done   = conn.execute(
            "SELECT COUNT(*) as c FROM tasks WHERE user_id=? AND done=1", (uid,)
        ).fetchone()["c"]
        tasks_total  = conn.execute(
            "SELECT COUNT(*) as c FROM tasks WHERE user_id=?", (uid,)
        ).fetchone()["c"]

    return render_template(
        "dashboard.html",
        user=current_user(),
        total_uses=total_uses,
        expense_sum=expense_sum,
        tasks_done=tasks_done,
        tasks_total=tasks_total,
        tool_counts=tool_counts,
    )

# ─────────────────────────── Tool routes (AJAX) ───────────────────────────

@app.route("/api/content", methods=["POST"])
@login_required
def api_content():
    data    = request.get_json()
    btype   = data.get("business_type", "business")
    goal    = data.get("goal", "increase sales")
    tone    = data.get("tone", "professional")
    result  = generate_content(btype, goal, tone)
    # Log usage
    with get_db() as conn:
        conn.execute(
            "INSERT INTO tool_logs (user_id, tool, input, output) VALUES (?,?,?,?)",
            (session["user_id"], "content", f"{btype}|{goal}|{tone}", result)
        )
    return jsonify({"result": result})

@app.route("/api/bio", methods=["POST"])
@login_required
def api_bio():
    data   = request.get_json()
    result = generate_bio(
        data.get("name", ""), data.get("business", ""),
        data.get("specialty", ""), data.get("years", "5")
    )
    with get_db() as conn:
        conn.execute(
            "INSERT INTO tool_logs (user_id, tool, input, output) VALUES (?,?,?,?)",
            (session["user_id"], "bio", str(data), result)
        )
    return jsonify({"result": result})

@app.route("/api/ideas", methods=["POST"])
@login_required
def api_ideas():
    data   = request.get_json()
    result = generate_ideas(
        data.get("industry", "services"),
        data.get("budget", "low"),
        data.get("skills", ""),
    )
    with get_db() as conn:
        conn.execute(
            "INSERT INTO tool_logs (user_id, tool, input, output) VALUES (?,?,?,?)",
            (session["user_id"], "ideas", str(data), str(result))
        )
    return jsonify({"ideas": result})

# ─── Expense routes ───

@app.route("/api/expenses", methods=["GET"])
@login_required
def get_expenses():
    uid = session["user_id"]
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM expenses WHERE user_id=? ORDER BY timestamp DESC LIMIT 30", (uid,)
        ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/expenses", methods=["POST"])
@login_required
def add_expense():
    data = request.get_json()
    uid  = session["user_id"]
    with get_db() as conn:
        conn.execute(
            "INSERT INTO expenses (user_id, label, amount, category) VALUES (?,?,?,?)",
            (uid, data.get("label"), float(data.get("amount", 0)), data.get("category", "Other"))
        )
    return jsonify({"ok": True})

@app.route("/api/expenses/<int:eid>", methods=["DELETE"])
@login_required
def delete_expense(eid):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM expenses WHERE id=? AND user_id=?", (eid, session["user_id"])
        )
    return jsonify({"ok": True})

# ─── Task routes ───

@app.route("/api/tasks", methods=["GET"])
@login_required
def get_tasks():
    uid = session["user_id"]
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM tasks WHERE user_id=? ORDER BY created DESC", (uid,)
        ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/tasks", methods=["POST"])
@login_required
def add_task():
    data = request.get_json()
    uid  = session["user_id"]
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (user_id, title) VALUES (?,?)",
            (uid, data.get("title", "Untitled Task"))
        )
        task_id = cur.lastrowid
        row = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
    return jsonify(dict(row))

@app.route("/api/tasks/<int:tid>", methods=["PATCH"])
@login_required
def toggle_task(tid):
    with get_db() as conn:
        conn.execute(
            "UPDATE tasks SET done = 1 - done WHERE id=? AND user_id=?",
            (tid, session["user_id"])
        )
    return jsonify({"ok": True})

@app.route("/api/tasks/<int:tid>", methods=["DELETE"])
@login_required
def delete_task(tid):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id=? AND user_id=?", (tid, session["user_id"])
        )
    return jsonify({"ok": True})

# ─────────────────────────── Run ───────────────────────────

if __name__ == "__main__":
    init_db()           # make sure tables exist
    app.run(debug=True) # remove debug=True in production
