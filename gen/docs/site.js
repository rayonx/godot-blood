(function () {
  var root = document.body.getAttribute("data-root") || "";
  var themeSelect = document.getElementById("theme-select");
  var menuBtn = document.getElementById("menu-btn");
  var sidebar = document.getElementById("sidebar");
  var cmdTrigger = document.getElementById("cmd-trigger");
  var cmdModal = document.getElementById("cmd-modal");
  var cmdInput = document.getElementById("cmd-input");
  var cmdList = document.getElementById("cmd-list");
  var cmdCount = document.getElementById("cmd-count");
  var cmdTabs = document.querySelectorAll(".cmd-tab");
  var helpBtn = document.getElementById("help-btn");
  var helpModal = document.getElementById("help-modal");
  var helpClose = document.getElementById("help-close");

  function getSavedTheme() {
    try {
      return localStorage.getItem("godot-blood-theme-v2") || "dark";
    } catch (e) {
      return "dark";
    }
  }

  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (themeSelect) {
      themeSelect.value = theme;
    }
    try {
      localStorage.setItem("godot-blood-theme-v2", theme);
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
    helpModal.classList.toggle("open", open);
  }

  if (helpBtn) helpBtn.addEventListener("click", function () { setHelpOpen(true); });
  if (helpClose) helpClose.addEventListener("click", function () { setHelpOpen(false); });
  if (helpModal) {
    helpModal.addEventListener("click", function (e) {
      if (e.target === helpModal) setHelpOpen(false);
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
    M: "guide",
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
    guide: ["M"],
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
  var activeKindTab = "all";
  var selectedIdx = -1;
  var currentResults = [];

  function buildFlatIndex() {
    if (flatItems !== null) return flatItems;
    var data = window.GODOT_BLOOD_INDEX;
    if (!data) return [];
    var out = [];
    var i, p, m, g, members, owner, path;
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
      g = data.groups[i];
      owner = g[0];
      path = g[1];
      members = g[2];
      var ownerLower = owner.toLowerCase();
      for (m = 0; m < members.length; m++) {
        var entry = members[m];
        var name = entry[1];
        var nameLower = name.toLowerCase();
        out.push({
          kind: entry[0],
          name: name,
          owner: owner,
          href: path + "#" + entry[2],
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
    var allowed = activeKindTab !== "all" ? KIND_PREFIXES[activeKindTab] : null;
    var colon = q.indexOf(":");
    if (colon > 0) {
      var prefix = q.slice(0, colon).toLowerCase();
      if (KIND_PREFIXES[prefix]) {
        allowed = KIND_PREFIXES[prefix];
        q = q.slice(colon + 1).trim();
      }
    }
    var items = buildFlatIndex();
    var ql = q.toLowerCase();
    var hasDot = ql.indexOf(".") !== -1;
    var scored = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (allowed && allowed.indexOf(it.kind) === -1) continue;
      if (!ql) {
        if (!it.alias && (it.kind === "M" || it.kind === "C" || it.kind === "B" || allowed)) {
          scored.push([it.kind === "M" ? 90 : 70, it]);
        }
        if (scored.length >= 40) break;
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

  function escapeHtml(s) {
    return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function renderCmdResults() {
    if (!cmdList || !cmdInput) return;
    currentResults = runSearch(cmdInput.value);
    selectedIdx = currentResults.length > 0 ? 0 : -1;
    if (cmdCount) {
      cmdCount.textContent = currentResults.length + " result" + (currentResults.length === 1 ? "" : "s");
    }
    if (currentResults.length === 0) {
      cmdList.innerHTML = '<div class="cmd-empty">No matching symbols for "' + escapeHtml(cmdInput.value) + '".</div>';
      return;
    }
    var html = "";
    for (var i = 0; i < currentResults.length; i++) {
      var r = currentResults[i];
      var cls = i === selectedIdx ? "search-item selected" : "search-item";
      var label = r.alias
        ? escapeHtml(r.name) + ' <span class="search-item-owner">&rarr; ' + escapeHtml(r.owner) + '</span>'
        : (r.owner ? '<span class="search-item-owner">' + escapeHtml(r.owner) + '.</span>' : '') + escapeHtml(r.name);
      var kindText = KIND_LABELS[r.kind] || r.kind;
      html += '<a class="' + cls + '" data-idx="' + i + '" href="' + root + r.href + '"><span class="search-item-name">' + label + '</span><span class="search-item-kind">' + kindText + '</span></a>';
    }
    cmdList.innerHTML = html;
  }

  function updateCmdSelection(next) {
    if (currentResults.length === 0 || !cmdList) return;
    selectedIdx = (next + currentResults.length) % currentResults.length;
    var nodes = cmdList.querySelectorAll(".search-item[data-idx]");
    for (var i = 0; i < nodes.length; i++) {
      if (i === selectedIdx) {
        nodes[i].classList.add("selected");
        nodes[i].scrollIntoView({ block: "nearest" });
      } else {
        nodes[i].classList.remove("selected");
      }
    }
  }

  function setCmdOpen(open) {
    if (!cmdModal) return;
    cmdModal.classList.toggle("open", open);
    if (open && cmdInput) {
      renderCmdResults();
      cmdInput.focus();
      cmdInput.select();
    }
  }

  if (cmdTrigger) {
    cmdTrigger.addEventListener("click", function () { setCmdOpen(true); });
  }
  if (cmdModal) {
    cmdModal.addEventListener("click", function (e) {
      if (e.target === cmdModal) setCmdOpen(false);
    });
  }
  if (cmdInput) {
    cmdInput.addEventListener("input", renderCmdResults);
    cmdInput.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        updateCmdSelection(selectedIdx + 1);
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        updateCmdSelection(selectedIdx - 1);
      } else if (e.key === "Enter" && selectedIdx >= 0 && currentResults[selectedIdx]) {
        e.preventDefault();
        window.location.href = root + currentResults[selectedIdx].href;
      } else if (e.key === "Escape") {
        setCmdOpen(false);
      }
    });
  }

  cmdTabs.forEach(function (tab) {
    tab.addEventListener("click", function () {
      cmdTabs.forEach(function (t) { t.classList.remove("active"); });
      tab.classList.add("active");
      activeKindTab = tab.getAttribute("data-kind") || "all";
      renderCmdResults();
      if (cmdInput) cmdInput.focus();
    });
  });

  document.addEventListener("keydown", function (e) {
    var tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : "";
    var typing = tag === "input" || tag === "textarea" || tag === "select";
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      setCmdOpen(!(cmdModal && cmdModal.classList.contains("open")));
    } else if (!typing && (e.key === "s" || e.key === "S" || e.key === "/")) {
      e.preventDefault();
      setCmdOpen(true);
    } else if (!typing && e.key === "?") {
      e.preventDefault();
      setHelpOpen(true);
    } else if (e.key === "Escape") {
      setCmdOpen(false);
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

  if (filterInput) filterInput.addEventListener("input", applyPageFilter);
  filterPills.forEach(function (pill) {
    pill.addEventListener("click", function () {
      filterPills.forEach(function (p) { p.classList.remove("active"); });
      pill.classList.add("active");
      activeTag = pill.getAttribute("data-tag") || "all";
      applyPageFilter();
    });
  });

  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc-list a"));
  if (tocLinks.length > 0) {
    var targets = tocLinks.map(function (a) {
      var id = a.getAttribute("href").slice(1);
      return { link: a, el: document.getElementById(id) };
    }).filter(function (x) { return x.el; });

    function updateToc() {
      var y = window.scrollY + 110;
      var current = targets[0];
      for (var i = 0; i < targets.length; i++) {
        if (targets[i].el.offsetTop <= y) current = targets[i];
      }
      tocLinks.forEach(function (a) { a.classList.remove("active"); });
      if (current) current.link.classList.add("active");
    }

    window.addEventListener("scroll", updateToc, { passive: true });
    updateToc();
  }
})();
