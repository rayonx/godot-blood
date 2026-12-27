(function () {
  var root = document.body.getAttribute("data-root") || "";
  var themeSelect = document.getElementById("theme-select");
  var searchInput = document.getElementById("search-input");
  var searchResults = document.getElementById("search-results");
  var menuBtn = document.getElementById("menu-btn");
  var sidebar = document.getElementById("sidebar");
  var helpBtn = document.getElementById("help-btn");
  var helpModal = document.getElementById("help-modal");
  var helpClose = document.getElementById("help-close");

  function getSavedTheme() {
    try {
      return localStorage.getItem("godot-blood-theme") || "system";
    } catch (e) {
      return "system";
    }
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (themeSelect) {
      themeSelect.value = theme;
    }
    try {
      localStorage.setItem("godot-blood-theme", theme);
    } catch (e) {}
  }

  applyTheme(getSavedTheme());
  if (themeSelect) {
    themeSelect.addEventListener("change", function () {
      applyTheme(themeSelect.value);
    });
  }

  if (menuBtn && sidebar) {
    menuBtn.addEventListener("click", function () {
      sidebar.classList.toggle("open");
    });
  }

  function setHelpOpen(open) {
    if (!helpModal) return;
    if (open) {
      helpModal.classList.add("open");
    } else {
      helpModal.classList.remove("open");
    }
  }

  if (helpBtn) {
    helpBtn.addEventListener("click", function () {
      setHelpOpen(true);
    });
  }
  if (helpClose) {
    helpClose.addEventListener("click", function () {
      setHelpOpen(false);
    });
  }
  if (helpModal) {
    helpModal.addEventListener("click", function (e) {
      if (e.target === helpModal) {
        setHelpOpen(false);
      }
    });
  }

  document.querySelectorAll(".copy-btn").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var wrap = btn.closest(".code-wrap");
      var code = wrap ? wrap.querySelector("code") : null;
      if (!code) return;
      var text = code.innerText;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          btn.textContent = "Copied";
          setTimeout(function () { btn.textContent = "Copy"; }, 1400);
        });
      }
    });
  });

  var KIND_LABELS = {
    M: "module",
    C: "class",
    B: "builtin",
    U: "fn",
    G: "enum",
    m: "method",
    v: "virtual",
    p: "prop",
    s: "signal",
    e: "enum",
    k: "const",
    o: "op",
    c: "ctor",
    f: "fn"
  };

  var KIND_PREFIXES = {
    module: ["M"],
    page: ["M"],
    class: ["C"],
    builtin: ["B"],
    struct: ["B", "C"],
    fn: ["U", "f", "m", "v"],
    func: ["U", "f", "m", "v"],
    utility: ["U"],
    method: ["m"],
    virtual: ["v"],
    prop: ["p"],
    property: ["p"],
    signal: ["s"],
    enum: ["G", "e"],
    const: ["k"],
    op: ["o"],
    ctor: ["c"]
  };

  var flatItems = null;

  function buildFlatIndex() {
    if (flatItems !== null) return flatItems;
    var data = window.GODOT_BLOOD_INDEX;
    if (!data) return [];
    var out = [];
    var i, p, m, members, owner, path, kind;
    for (i = 0; i < data.pages.length; i++) {
      p = data.pages[i];
      out.push({
        kind: p[0],
        name: p[1],
        owner: "",
        href: p[2],
        lower: p[1].toLowerCase(),
        fullLower: p[1].toLowerCase(),
        alias: false
      });
    }
    for (i = 0; i < data.groups.length; i++) {
      var g = data.groups[i];
      owner = g[0];
      path = g[1];
      members = g[2];
      var ownerLower = owner.toLowerCase();
      for (m = 0; m < members.length; m++) {
        var entry = members[m];
        kind = entry[0];
        var name = entry[1];
        var anchor = entry[2];
        var nameLower = name.toLowerCase();
        out.push({
          kind: kind,
          name: name,
          owner: owner,
          href: path + "#" + anchor,
          lower: nameLower,
          fullLower: ownerLower + "." + nameLower,
          alias: false
        });
      }
    }
    if (data.aliases) {
      for (i = 0; i < data.aliases.length; i++) {
        var a = data.aliases[i];
        out.push({
          kind: a[0],
          name: a[1],
          owner: a[2],
          href: a[3],
          lower: a[1].toLowerCase(),
          fullLower: a[1].toLowerCase(),
          alias: true
        });
      }
    }
    flatItems = out;
    return out;
  }

  function runSearch(raw) {
    var q = raw.trim();
    if (!q) return [];
    var allowed = null;
    var colon = q.indexOf(":");
    if (colon > 0) {
      var prefix = q.slice(0, colon).toLowerCase();
      if (KIND_PREFIXES[prefix]) {
        allowed = KIND_PREFIXES[prefix];
        q = q.slice(colon + 1).trim();
      }
    }
    if (!q && !allowed) return [];
    var ql = q.toLowerCase();
    var hasDot = ql.indexOf(".") !== -1;
    var items = buildFlatIndex();
    var scored = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (allowed && allowed.indexOf(it.kind) === -1) continue;
      if (!ql) {
        if (!it.alias) scored.push([50, it]);
        if (scored.length >= 60) break;
        continue;
      }
      var score = 0;
      if (it.lower === ql) {
        score = it.alias ? 115 : (it.owner ? 95 : 120);
      } else if (hasDot && it.fullLower === ql) {
        score = 110;
      } else if (it.lower.indexOf(ql) === 0) {
        score = it.alias ? 85 : (it.owner ? 72 : 98);
      } else if (hasDot && it.fullLower.indexOf(ql) === 0) {
        score = 88;
      } else if (it.lower.indexOf(ql) !== -1) {
        score = it.alias ? 55 : (it.owner ? 42 : 68);
      } else if (hasDot && it.fullLower.indexOf(ql) !== -1) {
        score = 60;
      } else {
        continue;
      }
      if (it.kind === "C" || it.kind === "B" || it.kind === "M") score += 6;
      if (it.kind === "U" || it.kind === "G") score += 4;
      scored.push([score, it]);
    }
    scored.sort(function (a, b) {
      if (b[0] !== a[0]) return b[0] - a[0];
      if (a[1].name.length !== b[1].name.length) return a[1].name.length - b[1].name.length;
      return a[1].fullLower < b[1].fullLower ? -1 : 1;
    });
    var seen = {};
    var unique = [];
    for (var j = 0; j < scored.length && unique.length < 40; j++) {
      var item = scored[j][1];
      var key = item.href + "|" + item.name;
      if (seen[key]) continue;
      seen[key] = true;
      unique.push(item);
    }
    return unique;
  }

  var selectedIdx = -1;
  var currentResults = [];

  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function renderResults(query) {
    if (!searchResults) return;
    if (!query.trim()) {
      searchResults.classList.remove("open");
      searchResults.innerHTML = "";
      currentResults = [];
      selectedIdx = -1;
      return;
    }
    currentResults = runSearch(query);
    selectedIdx = currentResults.length > 0 ? 0 : -1;
    var html = '<div class="search-meta"><span>' + currentResults.length + ' result' + (currentResults.length === 1 ? '' : 's') + '</span><span>Filters: class: builtin: fn: method: virtual: prop: signal: enum:</span></div>';
    if (currentResults.length === 0) {
      html += '<div class="search-item"><span class="search-item-owner">No matches for "' + escapeHtml(query) + '"</span></div>';
    } else {
      for (var i = 0; i < currentResults.length; i++) {
        var r = currentResults[i];
        var cls = i === selectedIdx ? "search-item selected" : "search-item";
        var label = r.alias
          ? escapeHtml(r.name) + ' <span class="search-item-owner">&rarr; ' + escapeHtml(r.owner) + '</span>'
          : (r.owner ? '<span class="search-item-owner">' + escapeHtml(r.owner) + '.</span>' : '') + escapeHtml(r.name);
        var kindText = KIND_LABELS[r.kind] || r.kind;
        html += '<a class="' + cls + '" data-idx="' + i + '" href="' + root + r.href + '"><span class="search-item-name">' + label + '</span><span class="search-item-kind">' + kindText + '</span></a>';
      }
    }
    searchResults.innerHTML = html;
    searchResults.classList.add("open");
  }

  function updateSelection(next) {
    if (currentResults.length === 0) return;
    selectedIdx = (next + currentResults.length) % currentResults.length;
    var nodes = searchResults.querySelectorAll(".search-item[data-idx]");
    for (var i = 0; i < nodes.length; i++) {
      if (i === selectedIdx) {
        nodes[i].classList.add("selected");
        nodes[i].scrollIntoView({ block: "nearest" });
      } else {
        nodes[i].classList.remove("selected");
      }
    }
  }

  if (searchInput) {
    searchInput.addEventListener("input", function () {
      renderResults(searchInput.value);
    });
    searchInput.addEventListener("focus", function () {
      if (searchInput.value.trim()) renderResults(searchInput.value);
    });
    searchInput.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        updateSelection(selectedIdx + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        updateSelection(selectedIdx - 1);
      } else if (e.key === "Enter" && selectedIdx >= 0 && currentResults[selectedIdx]) {
        e.preventDefault();
        window.location.href = root + currentResults[selectedIdx].href;
      } else if (e.key === "Escape") {
        searchResults.classList.remove("open");
        searchInput.blur();
      }
    });
  }

  document.addEventListener("click", function (e) {
    if (searchResults && searchInput && !searchResults.contains(e.target) && e.target !== searchInput) {
      searchResults.classList.remove("open");
    }
  });

  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
    var typing = tag === "input" || tag === "textarea" || tag === "select";
    if (!typing && (e.key === "s" || e.key === "S" || e.key === "/")) {
      if (searchInput) {
        e.preventDefault();
        searchInput.focus();
        searchInput.select();
      }
    } else if (!typing && e.key === "?") {
      e.preventDefault();
      setHelpOpen(true);
    } else if (e.key === "Escape") {
      setHelpOpen(false);
      if (sidebar) sidebar.classList.remove("open");
    }
  });

  var filterInput = document.getElementById("page-filter");
  var filterPills = document.querySelectorAll(".filter-pill");
  var filterRows = document.querySelectorAll("[data-filter-text]");
  var filterCount = document.getElementById("filter-count");
  var activeTag = "all";

  function applyPageFilter() {
    if (!filterRows.length) return;
    var q = filterInput ? filterInput.value.trim().toLowerCase() : "";
    var shown = 0;
    for (var i = 0; i < filterRows.length; i++) {
      var row = filterRows[i];
      var text = row.getAttribute("data-filter-text") || "";
      var tags = row.getAttribute("data-filter-tags") || "";
      var okText = !q || text.indexOf(q) !== -1;
      var okTag = activeTag === "all" || tags.indexOf(activeTag) !== -1;
      if (okText && okTag) {
        row.style.display = "";
        shown++;
      } else {
        row.style.display = "none";
      }
    }
    if (filterCount) {
      filterCount.textContent = shown + " of " + filterRows.length + " shown";
    }
  }

  if (filterInput) {
    filterInput.addEventListener("input", applyPageFilter);
  }
  filterPills.forEach(function (pill) {
    pill.addEventListener("click", function () {
      filterPills.forEach(function (p) { p.classList.remove("active"); });
      pill.classList.add("active");
      activeTag = pill.getAttribute("data-tag") || "all";
      applyPageFilter();
    });
  });
})();
