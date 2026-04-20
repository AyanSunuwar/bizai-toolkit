/* ============================================================
   dashboard.js — All tool logic: navigation, API calls, DOM updates
   ============================================================ */

// ═══════════════════════════════════════════
// SECTION NAVIGATION
// ═══════════════════════════════════════════

const sections = ["overview", "content", "bio", "ideas", "expenses", "tasks"];

function showSection(name) {
  // Hide all sections
  sections.forEach(s => {
    const el = document.getElementById("sec-" + s);
    if (el) el.classList.add("hidden");
  });

  // Show the target section
  const target = document.getElementById("sec-" + name);
  if (target) target.classList.remove("hidden");

  // Update sidebar active state
  document.querySelectorAll(".sidebar-nav a").forEach(a => {
    a.classList.toggle("active", a.dataset.section === name);
  });

  // Update topbar title
  const titles = {
    overview: "Overview",
    content:  "Content Generator",
    bio:      "Bio Generator",
    ideas:    "Business Ideas",
    expenses: "Cost Tracker",
    tasks:    "Productivity",
  };
  const tb = document.getElementById("topbarTitle");
  if (tb) tb.textContent = titles[name] || "Dashboard";

  // Close mobile sidebar
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");
  if (sidebar) sidebar.classList.remove("open");
  if (overlay) overlay.classList.remove("open");

  // Lazy-load data for data-driven sections
  if (name === "expenses") loadExpenses();
  if (name === "tasks")    loadTasks();
}

// Global helper used by quick-link buttons
window.goTo = showSection;

// Wire sidebar nav links
document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".sidebar-nav a[data-section]").forEach(a => {
    a.addEventListener("click", e => {
      e.preventDefault();
      showSection(a.dataset.section);
    });
  });

  // Default section
  showSection("overview");
});

// ═══════════════════════════════════════════
// HELPER: POST JSON to our Flask API
// ═══════════════════════════════════════════

async function apiPost(url, body) {
  const res = await fetch(url, {
    method:  "POST",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify(body),
  });
  return res.json();
}

async function apiDelete(url) {
  const res = await fetch(url, { method: "DELETE" });
  return res.json();
}

async function apiPatch(url, body = {}) {
  const res = await fetch(url, {
    method:  "PATCH",
    headers: { "Content-Type": "application/json" },
    body:    JSON.stringify(body),
  });
  return res.json();
}

// Copy text inside an element to clipboard
window.copyText = function(id) {
  const text = document.getElementById(id).textContent;
  navigator.clipboard.writeText(text).then(() => {
    alert("Copied to clipboard! ✅");
  });
};

// ═══════════════════════════════════════════
// CONTENT GENERATOR
// ═══════════════════════════════════════════

window.generateContent = async function() {
  const btype   = document.getElementById("ct-btype").value.trim() || "business";
  const goal    = document.getElementById("ct-goal").value.trim()  || "increase sales";
  const tone    = document.getElementById("ct-tone").value;
  const output  = document.getElementById("ct-output");
  const spinner = document.getElementById("ct-spinner");
  const copyRow = document.getElementById("ct-copy-row");

  spinner.classList.add("active");
  output.classList.remove("visible");
  copyRow.classList.add("hidden");

  try {
    const data = await apiPost("/api/content", { business_type: btype, goal, tone });
    output.textContent = data.result;
    output.classList.add("visible");
    copyRow.classList.remove("hidden");
  } catch (e) {
    output.textContent = "Error generating content. Please try again.";
    output.classList.add("visible");
  } finally {
    spinner.classList.remove("active");
  }
};

// ═══════════════════════════════════════════
// BIO GENERATOR
// ═══════════════════════════════════════════

window.generateBio = async function() {
  const name    = document.getElementById("bio-name").value.trim()  || "Your Name";
  const biz     = document.getElementById("bio-biz").value.trim()   || "Your Business";
  const spec    = document.getElementById("bio-spec").value.trim()  || "your services";
  const years   = document.getElementById("bio-years").value.trim() || "5";
  const output  = document.getElementById("bio-output");
  const spinner = document.getElementById("bio-spinner");
  const copyRow = document.getElementById("bio-copy-row");

  spinner.classList.add("active");
  output.classList.remove("visible");
  copyRow.classList.add("hidden");

  try {
    const data = await apiPost("/api/bio", { name, business: biz, specialty: spec, years });
    output.textContent = data.result;
    output.classList.add("visible");
    copyRow.classList.remove("hidden");
  } catch (e) {
    output.textContent = "Error generating bio. Please try again.";
    output.classList.add("visible");
  } finally {
    spinner.classList.remove("active");
  }
};

// ═══════════════════════════════════════════
// BUSINESS IDEA GENERATOR
// ═══════════════════════════════════════════

window.generateIdeas = async function() {
  const industry = document.getElementById("id-industry").value;
  const budget   = document.getElementById("id-budget").value;
  const skills   = document.getElementById("id-skills").value.trim();
  const grid     = document.getElementById("ideas-grid");
  const spinner  = document.getElementById("id-spinner");

  spinner.classList.add("active");
  grid.classList.remove("visible");
  grid.innerHTML = "";

  try {
    const data = await apiPost("/api/ideas", { industry, budget, skills });
    data.ideas.forEach(idea => {
      const diffClass = "badge-" + idea.difficulty.toLowerCase();
      grid.innerHTML += `
        <div class="idea-card">
          <h4>${idea.title}</h4>
          <p>${idea.description}</p>
          <span class="badge ${diffClass}">${idea.difficulty} Startup Difficulty</span>
        </div>`;
    });
    grid.classList.add("visible");
  } catch (e) {
    grid.innerHTML = `<p class="text-danger">Error generating ideas. Please try again.</p>`;
    grid.classList.add("visible");
  } finally {
    spinner.classList.remove("active");
  }
};

// ═══════════════════════════════════════════
// EXPENSE TRACKER
// ═══════════════════════════════════════════

async function loadExpenses() {
  const tbody = document.getElementById("expense-tbody");
  tbody.innerHTML = `<tr><td colspan="5" style="padding:1.5rem; text-align:center; color:var(--muted);">Loading…</td></tr>`;

  const data = await fetch("/api/expenses").then(r => r.json());
  renderExpenses(data);
}

function renderExpenses(rows) {
  const tbody = document.getElementById("expense-tbody");
  const totalEl = document.getElementById("total-val");

  if (!rows || rows.length === 0) {
    tbody.innerHTML = `<tr><td colspan="5" style="padding:1.5rem; text-align:center; color:var(--muted);">No expenses yet. Add one above!</td></tr>`;
    totalEl.textContent = "₹0";
    return;
  }

  let total = 0;
  tbody.innerHTML = rows.map(r => {
    total += r.amount;
    const date = r.timestamp ? r.timestamp.split("T")[0] : "—";
    return `
      <tr>
        <td>${r.label}</td>
        <td><span style="background:var(--surface2);padding:.2rem .6rem;border-radius:6px;font-size:.8rem;">${r.category}</span></td>
        <td>₹${r.amount.toFixed(2)}</td>
        <td style="color:var(--muted); font-size:.85rem;">${date}</td>
        <td>
          <button class="btn btn-danger btn-sm" onclick="deleteExpense(${r.id})">🗑</button>
        </td>
      </tr>`;
  }).join("");

  totalEl.textContent = `₹${total.toFixed(2)}`;
}

window.addExpense = async function() {
  const label  = document.getElementById("exp-label").value.trim();
  const amount = parseFloat(document.getElementById("exp-amount").value);
  const cat    = document.getElementById("exp-cat").value;

  if (!label) { alert("Please enter a description."); return; }
  if (isNaN(amount) || amount <= 0) { alert("Please enter a valid amount."); return; }

  await apiPost("/api/expenses", { label, amount, category: cat });
  document.getElementById("exp-label").value  = "";
  document.getElementById("exp-amount").value = "";
  loadExpenses();
};

window.deleteExpense = async function(id) {
  if (!confirm("Delete this expense?")) return;
  await apiDelete("/api/expenses/" + id);
  loadExpenses();
};

// ═══════════════════════════════════════════
// PRODUCTIVITY / TASK TRACKER
// ═══════════════════════════════════════════

let tasks = [];

async function loadTasks() {
  tasks = await fetch("/api/tasks").then(r => r.json());
  renderTasks();
}

function renderTasks() {
  const list = document.getElementById("task-list");
  const done  = tasks.filter(t => t.done).length;
  const total = tasks.length;

  // Progress bar
  document.getElementById("progress-label").textContent = `${done}/${total} tasks complete`;
  const pct = total ? (done / total * 100) : 0;
  document.getElementById("progress-bar").style.width = pct + "%";

  if (total === 0) {
    list.innerHTML = `<p class="text-muted" style="font-size:.9rem;">No tasks yet. Add one above!</p>`;
    return;
  }

  list.innerHTML = tasks.map(t => `
    <div class="task-item ${t.done ? 'done' : ''}" id="task-${t.id}">
      <div class="task-cb ${t.done ? 'checked' : ''}" onclick="toggleTask(${t.id})">
        ${t.done ? "✓" : ""}
      </div>
      <span class="task-title">${t.title}</span>
      <span class="task-del" onclick="deleteTask(${t.id})">✕</span>
    </div>`).join("");
}

window.addTask = async function() {
  const input = document.getElementById("task-input");
  const title = input.value.trim();
  if (!title) return;

  const task = await apiPost("/api/tasks", { title });
  tasks.unshift(task);
  renderTasks();
  input.value = "";
};

window.toggleTask = async function(id) {
  await apiPatch("/api/tasks/" + id);
  const task = tasks.find(t => t.id === id);
  if (task) task.done = !task.done;
  renderTasks();
};

window.deleteTask = async function(id) {
  await apiDelete("/api/tasks/" + id);
  tasks = tasks.filter(t => t.id !== id);
  renderTasks();
};
