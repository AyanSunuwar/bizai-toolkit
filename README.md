# 🚀 BizAI Toolkit — Small Business AI Platform

A complete Flask web app that helps small businesses with AI-powered content
generation, expense tracking, idea generation, and productivity management.

---

## 📁 Project Structure

```
bizai/
├── app.py               # Flask backend (routes, auth, AI logic, DB)
├── requirements.txt     # Python dependencies
├── bizai.db             # SQLite database (auto-created on first run)
├── templates/
│   ├── index.html       # Landing page
│   ├── login.html       # Login page
│   ├── signup.html      # Signup page
│   └── dashboard.html   # Main dashboard (all tools)
└── static/
    ├── css/
    │   └── style.css    # All styles (responsive, dark/light mode)
    └── js/
        ├── main.js      # Theme toggle + sidebar
        └── dashboard.js # All tool logic (AJAX calls, DOM updates)
```

---

## ⚡ Quick Start (Local Setup)

### Step 1 — Make sure Python 3.8+ is installed
```bash
python --version   # should be 3.8 or higher
```

### Step 2 — Open a terminal and navigate to the project folder
```bash
cd bizai
```

### Step 3 — Create a virtual environment (recommended)
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS / Linux:
source venv/bin/activate
```

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Run the app
```bash
python app.py
```

### Step 6 — Open your browser
```
http://127.0.0.1:5000
```

The SQLite database (`bizai.db`) is created automatically on first run.

---

## 🛠 Features

| Feature               | Description                                      |
|-----------------------|--------------------------------------------------|
| 🔐 Auth               | Signup / Login with hashed passwords (Werkzeug)  |
| ✍️ Content Generator  | Creates social posts by business type + goal     |
| 🪪 Bio Generator      | Writes professional business bios                |
| 💡 Idea Generator     | Suggests business ideas by industry + budget     |
| 💰 Cost Tracker       | Add / delete expenses with category breakdown    |
| 📋 Productivity       | Task list with progress bar + toggle complete    |
| 📊 Analytics          | Dashboard showing per-tool usage counts          |
| 🌙 Dark/Light Mode    | Persisted via localStorage                       |
| 📱 Mobile Responsive  | Sidebar collapses; touch-friendly layout         |

---

## 🔑 To use a real AI API (optional upgrade)

In `app.py`, replace the body of `generate_content()`, `generate_bio()`, and
`generate_ideas()` with calls to the OpenAI or Google Gemini API.

Example for OpenAI:
```python
import openai
openai.api_key = "sk-..."

def generate_content(business_type, goal, tone):
    response = openai.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": f"Write a {tone} social media post for a {business_type} to {goal}. Add relevant hashtags."}]
    )
    return response.choices[0].message.content
```

---

## 🔐 Security note

Before deploying to production:
1. Change `app.secret_key` in `app.py` to a long random string.
2. Set `debug=False` in `app.run()`.
3. Use environment variables for any API keys.
