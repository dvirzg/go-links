"""Single-file manager UI: list links, add, delete. Served at / and /settings."""

MANAGER_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>golinks</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      line-height: 1.5;
      max-width: 48rem;
      margin: 0 auto;
      padding: 1.5rem;
      color: #1a1a1a;
      background: #fafafa;
    }
    h1 { font-size: 1.25rem; font-weight: 600; margin: 0 0 1rem; }
    nav { margin-bottom: 1.5rem; }
    nav a {
      color: #2563eb;
      text-decoration: none;
      margin-right: 1rem;
    }
    nav a:hover { text-decoration: underline; }
    nav a.active { font-weight: 600; }
    .card {
      background: #fff;
      border: 1px solid #e5e7eb;
      border-radius: 8px;
      padding: 1rem;
      margin-bottom: 1rem;
    }
    .link-row {
      display: flex;
      align-items: center;
      gap: 0.75rem;
      padding: 0.5rem 0;
      border-bottom: 1px solid #f3f4f6;
    }
    .link-row:last-child { border-bottom: none; }
    .link-name { font-weight: 500; min-width: 6rem; }
    .link-url { color: #6b7280; font-size: 0.875rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; }
    .link-url a { color: #2563eb; text-decoration: none; }
    .btn {
      font: inherit;
      cursor: pointer;
      padding: 0.375rem 0.75rem;
      border-radius: 6px;
      border: 1px solid #d1d5db;
      background: #fff;
    }
    .btn:hover { background: #f9fafb; }
    .btn-danger { border-color: #fca5a5; color: #b91c1c; }
    .btn-danger:hover { background: #fef2f2; }
    .btn-primary { background: #2563eb; color: #fff; border-color: #2563eb; }
    .btn-primary:hover { background: #1d4ed8; }
    form { display: flex; flex-direction: column; gap: 0.75rem; }
    label { display: block; font-size: 0.875rem; font-weight: 500; }
    input { padding: 0.5rem; border: 1px solid #d1d5db; border-radius: 6px; font: inherit; }
    .empty { color: #6b7280; padding: 1rem 0; }
    #error { color: #b91c1c; font-size: 0.875rem; margin-top: 0.5rem; }
  </style>
</head>
<body>
  <h1>golinks</h1>
  <nav>
    <a href="/" id="nav-home">Home</a>
    <a href="/settings" id="nav-settings">Settings</a>
  </nav>
  <main id="main"></main>
  <script>
    const API = "/api/links";
    function setNav(path) {
      document.querySelectorAll("nav a").forEach(a => { a.classList.remove("active"); if (a.getAttribute("href") === path) a.classList.add("active"); });
    }
    async function api(method, path, body) {
      const r = await fetch(API + (path || ""), { method, headers: body ? { "Content-Type": "application/json" } : {}, body: body ? JSON.stringify(body) : undefined });
      if (!r.ok) throw new Error(await r.text() || r.statusText);
      return r.status === 204 ? null : r.json();
    }
    function renderHome(links) {
      const entries = Object.entries(links).sort((a, b) => a[0].localeCompare(b[0]));
      setNav("/");
      document.getElementById("main").innerHTML = `
        <div class="card">
          <h2 style="font-size:1rem;margin:0 0 0.5rem">Links</h2>
          ${entries.length ? entries.map(([name, url]) => `
            <div class="link-row">
              <span class="link-name">${escapeHtml(name)}</span>
              <span class="link-url"><a href="${escapeAttr(url)}" target="_blank" rel="noopener">${escapeHtml(url)}</a></span>
              <a href="/${encodeURIComponent(name)}" class="btn">Go</a>
            </div>
          `).join("") : "<p class=\"empty\">No links. Add one in Settings.</p>"}
        </div>
      `;
    }
    function renderSettings(links) {
      setNav("/settings");
      const entries = Object.entries(links).sort((a, b) => a[0].localeCompare(b[0]));
      document.getElementById("main").innerHTML = `
        <div class="card">
          <h2 style="font-size:1rem;margin:0 0 0.75rem">Add link</h2>
          <form id="add-form">
            <div>
              <label for="name">Name</label>
              <input id="name" name="name" required placeholder="e.g. docs">
            </div>
            <div>
              <label for="url">URL</label>
              <input id="url" name="url" type="url" required placeholder="https://...">
            </div>
            <p id="error"></p>
            <button type="submit" class="btn btn-primary">Add</button>
          </form>
        </div>
        <div class="card">
          <h2 style="font-size:1rem;margin:0 0 0.5rem">All links</h2>
          ${entries.length ? entries.map(([name, url]) => `
            <div class="link-row">
              <span class="link-name">${escapeHtml(name)}</span>
              <span class="link-url">${escapeHtml(url)}</span>
              <button type="button" class="btn btn-danger" data-name="${escapeAttr(name)}">Delete</button>
            </div>
          `).join("") : "<p class=\"empty\">No links yet.</p>"}
        </div>
      `;
      document.getElementById("add-form").addEventListener("submit", onAdd);
      document.getElementById("main").querySelectorAll(".btn-danger").forEach(btn => btn.addEventListener("click", () => onDelete(btn.dataset.name)));
    }
    function escapeHtml(s) {
      const d = document.createElement("div");
      d.textContent = s;
      return d.innerHTML;
    }
    function escapeAttr(s) {
      return escapeHtml(s).replace(/"/g, "&quot;");
    }
    async function onAdd(e) {
      e.preventDefault();
      const err = document.getElementById("error");
      err.textContent = "";
      const name = document.getElementById("name").value.trim();
      const url = document.getElementById("url").value.trim();
      try {
        await api("POST", "", { name, url });
        document.getElementById("name").value = "";
        document.getElementById("url").value = "";
        load();
      } catch (x) {
        err.textContent = x.message;
      }
    }
    async function onDelete(name) {
      if (!confirm("Delete " + name + "?")) return;
      await api("DELETE", "/" + encodeURIComponent(name));
      load();
    }
    async function load() {
      const links = await api("GET", "");
      const path = location.pathname.replace(/\\/$/, "") || "/";
      if (path === "/settings") renderSettings(links);
      else renderHome(links);
    }
    load();
  </script>
</body>
</html>
"""
