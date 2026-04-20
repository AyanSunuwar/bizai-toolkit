/* ============================================================
   main.js — Shared JS: dark-mode toggle + mobile sidebar
   ============================================================ */

// ── Dark / Light mode ──────────────────────────────────────

const THEME_KEY = "bizai_theme";

function applyTheme(theme) {
  if (theme === "light") {
    document.body.classList.add("light");
    document.querySelectorAll(".theme-toggle").forEach(b => b.textContent = "☀️");
  } else {
    document.body.classList.remove("light");
    document.querySelectorAll(".theme-toggle").forEach(b => b.textContent = "🌙");
  }
}

function toggleTheme() {
  const current = localStorage.getItem(THEME_KEY) || "dark";
  const next = current === "dark" ? "light" : "dark";
  localStorage.setItem(THEME_KEY, next);
  applyTheme(next);
}

// Apply saved theme immediately (avoids flash)
applyTheme(localStorage.getItem(THEME_KEY) || "dark");

document.addEventListener("DOMContentLoaded", () => {
  // Wire all theme toggle buttons
  document.querySelectorAll(".theme-toggle").forEach(btn => {
    btn.addEventListener("click", toggleTheme);
  });

  // ── Mobile sidebar ──────────────────────────────────────
  const hamburger = document.getElementById("hamburger");
  const sidebar   = document.getElementById("sidebar");
  const overlay   = document.getElementById("sidebarOverlay");

  if (hamburger && sidebar && overlay) {
    hamburger.addEventListener("click", () => {
      sidebar.classList.toggle("open");
      overlay.classList.toggle("open");
    });
    overlay.addEventListener("click", () => {
      sidebar.classList.remove("open");
      overlay.classList.remove("open");
    });
  }

  // ── Collapsible tool panels ──────────────────────────────
  document.querySelectorAll(".tool-panel-header").forEach(header => {
    header.addEventListener("click", () => {
      const panel = header.closest(".tool-panel");
      panel.classList.toggle("open");
    });
  });
});
