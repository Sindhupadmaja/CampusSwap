/* CampusSwap – small progressive enhancements. Every feature also works without JS. */
(function () {
  "use strict";

  function getCookie(name) {
    const m = document.cookie.match("(^|;)\\s*" + name + "\\s*=\\s*([^;]+)");
    return m ? decodeURIComponent(m.pop()) : "";
  }

  // ---- Favourite hearts: toggle without a page reload ----
  document.addEventListener("submit", function (e) {
    const form = e.target.closest("form.js-fav");
    if (!form) return;
    e.preventDefault();
    const btn = form.querySelector("button");
    btn.disabled = true;
    fetch(form.action, {
      method: "POST",
      headers: { "X-CSRFToken": getCookie("csrftoken") || form.querySelector("[name=csrfmiddlewaretoken]").value, "X-Requested-With": "XMLHttpRequest" },
      credentials: "same-origin",
    })
      .then(function (r) { return r.json().then(function (d) { return { status: r.status, data: d }; }); })
      .then(function (res) {
        if (res.status === 401 && res.data.login_url) { window.location = res.data.login_url; return; }
        const saved = res.data.saved;
        document.querySelectorAll('form.js-fav[action="' + form.getAttribute("action") + '"]').forEach(function (f) {
          const b = f.querySelector("button");
          const icon = b.querySelector(".bi");
          icon.className = "bi " + (saved ? "bi-heart-fill" : "bi-heart");
          b.setAttribute("aria-pressed", saved ? "true" : "false");
          b.setAttribute("title", saved ? "Remove from favourites" : "Save to favourites");
          const lbl = b.querySelector(".fav-label");
          if (lbl) lbl.textContent = saved ? "Saved" : "Save";
        });
        const badge = document.getElementById("fav-count");
        if (badge && typeof res.data.count === "number") {
          badge.textContent = res.data.count;
          badge.classList.toggle("d-none", res.data.count === 0);
        }
      })
      .catch(function () { form.submit(); })
      .finally(function () { btn.disabled = false; });
  });

  // ---- Listing gallery thumbnails ----
  document.querySelectorAll("[data-gallery]").forEach(function (g) {
    const main = g.querySelector(".gallery-main img");
    g.querySelectorAll(".gallery-thumbs button").forEach(function (b) {
      b.addEventListener("click", function () {
        main.src = b.dataset.src;
        g.querySelectorAll(".gallery-thumbs button").forEach(function (x) { x.classList.remove("active"); });
        b.classList.add("active");
      });
    });
  });

  // ---- Photo picker: drag & drop + previews + client-side limit ----
  document.querySelectorAll("[data-dropzone]").forEach(function (zone) {
    const input = zone.querySelector("input[type=file]");
    const grid = document.getElementById(zone.dataset.preview);
    const msg = document.getElementById(zone.dataset.msg);
    const max = parseInt(zone.dataset.max || "5", 10);
    const maxMb = parseInt(zone.dataset.maxmb || "5", 10);
    zone.addEventListener("click", function (e) { if (e.target !== input) input.click(); });
    zone.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); input.click(); } });
    ["dragenter", "dragover"].forEach(function (ev) { zone.addEventListener(ev, function (e) { e.preventDefault(); zone.classList.add("drag"); }); });
    ["dragleave", "drop"].forEach(function (ev) { zone.addEventListener(ev, function (e) { e.preventDefault(); zone.classList.remove("drag"); }); });
    zone.addEventListener("drop", function (e) { input.files = e.dataTransfer.files; input.dispatchEvent(new Event("change")); });
    input.addEventListener("change", function () {
      grid.innerHTML = "";
      msg.textContent = "";
      msg.className = "small mt-2";
      const files = Array.from(input.files);
      if (files.length > max) { msg.textContent = "You picked " + files.length + " photos – only " + max + " allowed here. Please choose fewer."; msg.classList.add("text-danger"); }
      files.forEach(function (f) {
        if (f.size > maxMb * 1024 * 1024) { msg.textContent = "“" + f.name + "” is over " + maxMb + " MB."; msg.classList.add("text-danger"); }
        if (!f.type.startsWith("image/")) return;
        const img = document.createElement("img");
        img.alt = f.name;
        img.src = URL.createObjectURL(f);
        grid.appendChild(img);
      });
      if (!msg.textContent && files.length) { msg.textContent = files.length + " photo" + (files.length > 1 ? "s" : "") + " ready to upload."; msg.classList.add("text-success"); }
    });
  });

  // ---- Password strength hint on sign-up ----
  const pw = document.getElementById("id_password1");
  const meter = document.getElementById("pw-meter");
  if (pw && meter) {
    const bar = meter.querySelector("span");
    const label = document.getElementById("pw-label");
    pw.addEventListener("input", function () {
      const v = pw.value;
      let s = 0;
      if (v.length >= 8) s++;
      if (v.length >= 12) s++;
      if (/[A-Z]/.test(v) && /[a-z]/.test(v)) s++;
      if (/\d/.test(v)) s++;
      if (/[^A-Za-z0-9]/.test(v)) s++;
      if (/^\d+$/.test(v)) s = Math.min(s, 1);
      const levels = [["0%", "#eceef2", ""], ["25%", "#d64545", "Too weak"], ["45%", "#e67e22", "Weak"], ["65%", "#f5a623", "Okay"], ["85%", "#2e9e5b", "Strong"], ["100%", "#1f7a46", "Very strong"]];
      const lv = v ? levels[Math.max(1, s)] : levels[0];
      bar.style.width = lv[0]; bar.style.background = lv[1]; label.textContent = lv[2];
    });
  }

  // ---- Show/hide password toggles ----
  document.querySelectorAll("[data-toggle-pw]").forEach(function (b) {
    b.addEventListener("click", function () {
      const input = document.getElementById(b.dataset.togglePw);
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      b.querySelector(".bi").className = "bi " + (show ? "bi-eye-slash" : "bi-eye");
      b.setAttribute("aria-label", show ? "Hide password" : "Show password");
    });
  });

  // ---- Prevent double submits ----
  document.querySelectorAll("form[data-once]").forEach(function (f) {
    f.addEventListener("submit", function () {
      const b = f.querySelector("[type=submit]");
      if (b) { setTimeout(function () { b.disabled = true; b.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Working…'; }, 0); }
    });
  });

  // ---- Scroll chat to the latest message ----
  const chat = document.querySelector(".chat");
  if (chat) chat.scrollTop = chat.scrollHeight;

  // ---- Auto-dismiss success toasts ----
  document.querySelectorAll(".toast-stack .alert-success").forEach(function (a) {
    setTimeout(function () { if (window.bootstrap) bootstrap.Alert.getOrCreateInstance(a).close(); }, 5000);
  });
})();

/* ---- Live search: the Browse box asks the REST API (/api/v1/listings/?q=) as you type ---- */
(function () {
  "use strict";
  const input = document.querySelector("[data-live-search]");
  if (!input) return;
  const box = document.getElementById("live-results");
  const api = input.dataset.liveSearch;
  let timer = null, controller = null, active = -1;

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function hide() { box.classList.add("d-none"); box.innerHTML = ""; active = -1; }
  function price(p) { const n = Number(p); return n === 0 ? "Free" : "$" + (Number.isInteger(n) ? n : n.toFixed(2)); }

  input.addEventListener("input", function () {
    const q = input.value.trim();
    clearTimeout(timer);
    if (q.length < 2) { hide(); return; }
    timer = setTimeout(function () {
      if (controller) controller.abort();
      controller = new AbortController();
      fetch(api + "?page_size=5&q=" + encodeURIComponent(q), { headers: { Accept: "application/json" }, signal: controller.signal })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          const items = data.results || [];
          box.innerHTML = items.length
            ? items.map(function (it) {
                return '<a role="option" href="' + esc(it.url) + '">' +
                  (it.cover ? '<img src="' + esc(it.cover) + '" alt="">' : '<span class="ph"></span>') +
                  '<span><span class="t d-block">' + esc(it.title) + '</span><span class="m">' + price(it.price) +
                  (it.course ? " · " + esc(it.course) : "") + " · " + esc(it.condition) + "</span></span></a>";
              }).join("") + '<div class="empty">Press Enter to see all ' + esc(data.count) + " result" + (data.count === 1 ? "" : "s") + "</div>"
            : '<div class="empty">No quick matches – press Enter to search everything.</div>';
          box.classList.remove("d-none");
          active = -1;
        })
        .catch(function () { /* aborted or offline: normal search still works */ });
    }, 250);
  });
  input.addEventListener("keydown", function (e) {
    const links = box.querySelectorAll("a");
    if (!links.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      active = (active + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
      links.forEach(function (l, i) { l.classList.toggle("active", i === active); });
    } else if (e.key === "Enter" && active >= 0) {
      e.preventDefault(); window.location = links[active].href;
    } else if (e.key === "Escape") { hide(); }
  });
  document.addEventListener("click", function (e) { if (!box.contains(e.target) && e.target !== input) hide(); });
})();

/* ---- "About this book": filled from the async view, which calls two Open Library APIs at once ---- */
(function () {
  "use strict";
  const card = document.querySelector("[data-book-info]");
  if (!card) return;
  const body = card.querySelector("[data-book-body]");
  const meta = card.querySelector("[data-book-meta]");
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  fetch(card.dataset.bookInfo, { headers: { Accept: "application/json" } })
    .then(function (r) { return r.json(); })
    .then(function (d) {
      if (!d.available) {
        meta.textContent = "";
        body.innerHTML = '<p class="text-muted mb-0">Book details aren\'t available right now (Open Library couldn\'t be reached).</p>';
        return;
      }
      const rows = [
        ["Authors", (d.authors || []).join(", ")],
        ["Publisher", (d.publishers || []).join(", ")],
        ["Published", d.publish_date],
        ["First published", d.first_published],
        ["Pages", d.pages],
        ["Editions", d.editions],
        ["Subjects", (d.subjects || []).join(", ")],
      ].filter(function (r) { return r[1]; });
      body.innerHTML = '<dl>' + rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + esc(r[1]) + "</dd>"; }).join("") + "</dl>" +
        '<a class="small d-inline-block mt-2" href="' + esc(d.source_url) + '" target="_blank" rel="noopener">View on Open Library</a>';
      meta.textContent = d.cached ? "From cache" : "Loaded " + d.requests + " APIs at once in " + d.ms + " ms";
    })
    .catch(function () { meta.textContent = ""; body.innerHTML = '<p class="text-muted mb-0">Book details unavailable.</p>'; });
})();

// ---- Real-time messages over a WebSocket (Week 9-II: Django Channels) ----
(function () {
  const path = document.body.dataset.ws;
  if (!path || !("WebSocket" in window)) return;
  const badge = document.querySelector("[data-unread-badge]");
  const toasts = document.querySelector("[data-live-toasts]");
  const chat = document.querySelector(".chat[data-thread-listing]");
  const dot = document.querySelector("[data-live-status]");
  const label = document.querySelector("[data-live-label]");
  let retry = 1000;

  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function status(on) {
    if (dot) dot.classList.toggle("on", on);
    if (label) label.textContent = on ? "Live – new messages appear instantly" : "Reconnecting…";
  }
  function bubble(text, mine, time) {
    if (!chat) return;
    const empty = chat.querySelector(".text-center");
    if (empty) empty.remove();
    const d = document.createElement("div");
    d.className = "bubble " + (mine ? "me" : "them");
    d.innerHTML = esc(text) + '<div class="time">' + esc(time) + "</div>";
    chat.appendChild(d);
    chat.scrollTop = chat.scrollHeight;
  }
  function setUnread(n) {
    if (!badge || n == null) return;
    badge.textContent = n;
    badge.classList.toggle("d-none", !n);
  }
  function toast(m) {
    if (!toasts) return;
    const a = document.createElement("a");
    a.className = "live-toast";
    a.href = m.url;
    a.innerHTML = "<strong><i class='bi bi-chat-dots me-1'></i>" + esc(m.sender_name) + "</strong><span class='text-muted small'>about " + esc(m.listing_title) + "</span><div>" + esc(m.body.slice(0, 90)) + "</div>";
    toasts.appendChild(a);
    setTimeout(function () { a.remove(); }, 7000);
  }

  function connect() {
    const ws = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + path);
    ws.onopen = function () { retry = 1000; status(true); };
    ws.onclose = function (e) {
      status(false);
      if (e.code === 4401) return; // not logged in
      setTimeout(connect, retry); retry = Math.min(retry * 2, 15000);
    };
    ws.onmessage = function (e) {
      const m = JSON.parse(e.data);
      if (m.type === "unread") { setUnread(m.unread_count); return; }
      if (m.type !== "message") return;
      const here = chat && String(m.listing_id) === chat.dataset.threadListing && String(m.sender_id) === chat.dataset.threadUser;
      if (here) {
        bubble(m.body, false, m.sent_at_display || "just now");
        ws.send(JSON.stringify({ type: "read", id: m.id })); // we're looking at it

      } else {
        setUnread(m.unread_count);
        toast(m);
      }
    };
  }
  connect();

  // Send chat messages without reloading the page.
  const form = document.querySelector("form[data-chat-form]");
  if (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      const box = form.querySelector("textarea");
      const text = box.value.trim();
      if (!text) return;
      const btn = form.querySelector("[type=submit]");
      btn.disabled = true;
      fetch(form.action || location.href, { method: "POST", body: new FormData(form), headers: { "X-Requested-With": "XMLHttpRequest" } })
        .then(function (r) { if (!r.ok) throw r; return r.json(); })
        .then(function (d) { bubble(d.body, true, d.sent_at); box.value = ""; })
        .catch(function () { form.submit(); })
        .finally(function () { btn.disabled = false; box.focus(); });
    });
  }
})();
