(function () {
  if (window.__PROTO_MARK_LOADED__) return;
  window.__PROTO_MARK_LOADED__ = true;

  var CAT_ORDER = ["口径", "权限", "流转", "校验", "结果"];
  var ANCHOR_LABELS = {
    field: "字段与列",
    input: "表单控件",
    action: "按钮操作",
    page: "页面规则",
  };
  var QUERY_BLOCK_ALIASES = new Set(["筛选条件", "查询条件", "筛选区", "查询区"]);
  var GAP = 8;

  function isDebugMode() {
    var host = location.hostname;
    if (host === "localhost" || host === "127.0.0.1") return true;
    try {
      return new URLSearchParams(location.search).get("mark") === "1";
    } catch (_) {
      return false;
    }
  }

  function stripHtmlCommentsKeepLines(raw) {
    return raw.replace(/<!--[\s\S]*?-->/g, function (match) {
      return match.replace(/[^\n]/g, "");
    });
  }

  function parseNotes(rawText) {
    var normalized = String(rawText || "").replace(/\r\n/g, "\n").replace(/\r/g, "\n");
    var cleaned = stripHtmlCommentsKeepLines(normalized);
    var lines = cleaned.split("\n");

    var entries = [];
    var issues = [];
    var seenIds = new Set();
    var currentPage = "";
    var currentEntry = null;
    var currentCat = null;

    function getOrCreateCategory(entry, title) {
      for (var i = 0; i < entry.categories.length; i++) {
        if (entry.categories[i].title === title) return entry.categories[i];
      }
      var catObj = { title: title, items: [] };
      entry.categories.push(catObj);
      return catObj;
    }

    for (var i = 0; i < lines.length; i++) {
      var lineNo = i + 1;
      var line = lines[i].trim();
      if (!line) continue;

      if (line.indexOf("# ") === 0) {
        currentPage = line.slice(2).trim();
        currentEntry = null;
        currentCat = null;
        if (!currentPage) {
          issues.push("L" + lineNo + ": # 页面标题为空");
        }
        continue;
      }

      if (line.indexOf("## ") === 0) {
        currentCat = null;
        var rest = line.slice(3).trim();
        if (!currentPage) {
          issues.push("L" + lineNo + ": 「" + rest + "」缺少所属 # 页面标题");
          currentEntry = null;
          continue;
        }
        var m = rest.match(/^(\d+)\s+(.+?)\s+(field|input|action|page)(?:\s+(.+))?$/);
        if (!m) {
          issues.push("L" + lineNo + ": 标题格式异常「" + rest + "」，应为「编号 控件名 锚点 [区块或弹窗名]」");
          currentEntry = null;
          continue;
        }
        var idStr = m[1];
        if (Number(idStr) <= 0) {
          issues.push("L" + lineNo + ": 编号必须为正整数「" + idStr + "」");
        }
        if (seenIds.has(idStr)) {
          issues.push("L" + lineNo + ": 编号 " + idStr + " 重复");
        }
        seenIds.add(idStr);
        currentEntry = {
          uid: entries.length,
          id: idStr,
          label: m[2].trim(),
          anchor: m[3],
          block: (m[4] || "").trim(),
          page: currentPage,
          categories: [],
        };
        entries.push(currentEntry);
        continue;
      }

      if (line.indexOf("### ") === 0) {
        var catTitle = line.slice(4).trim();
        if (!currentEntry) {
          issues.push("L" + lineNo + ": 类别「" + catTitle + "」缺少所属 ## 控件标题");
          currentCat = null;
          continue;
        }
        if (CAT_ORDER.indexOf(catTitle) === -1) {
          issues.push("L" + lineNo + ": 未知类别「" + catTitle + "」，仅支持 口径/权限/流转/校验/结果");
          currentCat = null;
          continue;
        }
        currentCat = getOrCreateCategory(currentEntry, catTitle);
        continue;
      }

      if (line.indexOf("- ") === 0) {
        var itemText = line.slice(2).trim();
        if (!currentEntry || !currentCat) {
          issues.push("L" + lineNo + ": 悬空条目「" + itemText.slice(0, 32) + "」");
          continue;
        }
        if (itemText) {
          currentCat.items.push(itemText);
        }
        continue;
      }

      issues.push("L" + lineNo + ": 无法识别的内容「" + line.slice(0, 40) + "」");
    }

    entries.forEach(function (entry) {
      entry.categories = entry.categories
        .filter(function (c) {
          return c.items.length > 0;
        })
        .sort(function (a, b) {
          return CAT_ORDER.indexOf(a.title) - CAT_ORDER.indexOf(b.title);
        });
    });

    return { entries: entries, issues: issues };
  }

  function isElementVisible(el) {
    if (!el || !el.isConnected) return false;
    if (el.closest(".ant-table-measure-row")) return false;
    var style = window.getComputedStyle(el);
    if (style.display === "none" || style.visibility === "hidden") return false;
    var rect = el.getBoundingClientRect();
    return rect.width > 0 && rect.height > 0;
  }

  function isRectBadgeable(el, rect) {
    var vw = window.innerWidth;
    var vh = window.innerHeight;
    if (rect.bottom <= 4 || rect.top >= vh - 4 || rect.right <= 4 || rect.left >= vw - 4) {
      return false;
    }
    var clipParent = el.closest(".ant-table-content, .ant-table-header, .ant-table-body, .ant-modal-body, .ant-drawer-body");
    if (clipParent) {
      var cRect = clipParent.getBoundingClientRect();
      if (
        rect.right <= cRect.left + 2 ||
        rect.left >= cRect.right - 2 ||
        rect.bottom <= cRect.top + 2 ||
        rect.top >= cRect.bottom - 2
      ) {
        return false;
      }
    }
    return true;
  }

  function overlayRoots() {
    var wraps = Array.prototype.slice.call(
      document.querySelectorAll(".ant-modal-wrap, .ant-drawer-content-wrapper")
    );
    var vw = window.innerWidth;
    var vh = window.innerHeight;
    return wraps.filter(function (wrap) {
      if (!isElementVisible(wrap)) return false;
      var drawer = wrap.closest(".ant-drawer");
      if (drawer && window.getComputedStyle(drawer).display === "none") return false;
      var rect = wrap.getBoundingClientRect();
      return rect.right > 0 && rect.left < vw && rect.bottom > 0 && rect.top < vh;
    });
  }

  function cleanCardTitle(titleEl) {
    if (!titleEl) return "";
    var clone = titleEl.cloneNode(true);
    clone.querySelectorAll(".ant-badge, .ant-scroll-number").forEach(function (n) {
      n.remove();
    });
    return clone.textContent.trim();
  }

  function matchesContainerTitle(box, blockName) {
    if (!isElementVisible(box)) return false;
    var isFilterBlock =
      QUERY_BLOCK_ALIASES.has(blockName) ||
      blockName.indexOf("筛选") !== -1 ||
      blockName.indexOf("查询") !== -1;
    if (
      (box.classList.contains("proto-query-card") || box.classList.contains("proto-toolbar")) &&
      isFilterBlock
    ) {
      return true;
    }
    if (box.classList.contains("ant-modal")) {
      var modalTitle = box.querySelector(".ant-modal-title");
      if (modalTitle && modalTitle.textContent.trim() === blockName) return true;
    }
    if (box.classList.contains("ant-drawer") || box.classList.contains("ant-drawer-content-wrapper")) {
      var drawerTitle = box.querySelector(".ant-drawer-title");
      if (drawerTitle && drawerTitle.textContent.trim() === blockName) return true;
    }
    if (box.classList.contains("ant-card")) {
      var headTitle = box.querySelector(":scope > .ant-card-head .ant-card-head-title");
      var descTitle = box.querySelector(":scope > .ant-card-body .ant-descriptions-title");
      if (headTitle && cleanCardTitle(headTitle) === blockName) return true;
      if (descTitle && descTitle.textContent.trim() === blockName) return true;
    }
    return false;
  }

  function narrowScopes(scopes, blockName) {
    if (!blockName) return scopes;
    var matched = [];
    for (var i = 0; i < scopes.length; i++) {
      var scope = scopes[i];
      if (scope.classList && scope.classList.contains("ant-drawer-content-wrapper")) {
        if (matchesContainerTitle(scope, blockName)) {
          matched.push(scope);
          continue;
        }
      }
      var candidates = Array.prototype.slice.call(
        scope.querySelectorAll(".ant-modal, .ant-drawer, .ant-card, .proto-query-card, .proto-toolbar")
      );
      if (
        scope.matches &&
        scope.matches(".ant-modal, .ant-drawer, .ant-card, .proto-query-card, .proto-toolbar")
      ) {
        candidates.unshift(scope);
      }
      for (var j = 0; j < candidates.length; j++) {
        var box = candidates[j];
        if (matchesContainerTitle(box, blockName) && matched.indexOf(box) === -1) {
          matched.push(box);
        }
      }
    }
    return matched;
  }

  function findByAttr(scopes, selector, attrName, attrValue, extraFilter) {
    for (var i = 0; i < scopes.length; i++) {
      var nodes = scopes[i].querySelectorAll(selector);
      for (var j = 0; j < nodes.length; j++) {
        var el = nodes[j];
        if ((el.getAttribute(attrName) || "").trim() !== attrValue) continue;
        if (extraFilter && !extraFilter(el)) continue;
        if (!isElementVisible(el)) continue;
        return el;
      }
    }
    return null;
  }

  function findControlElement(entry, scopes) {
    var targetScopes = narrowScopes(scopes, entry.block);
    if (!targetScopes.length) return null;

    var label = entry.label;
    if (entry.anchor === "field") {
      return (
        findByAttr(targetScopes, "th [data-field]", "data-field", label) ||
        findByAttr(targetScopes, ".ant-descriptions-item-label [data-field]", "data-field", label) ||
        findByAttr(targetScopes, ".ant-descriptions-item-content [data-field]", "data-field", label) ||
        findByAttr(
          targetScopes,
          "[data-field]:not(.proto-field-control)",
          "data-field",
          label,
          function (el) {
            return !el.closest("td, .ant-form-item-label");
          }
        )
      );
    }
    if (entry.anchor === "input") {
      return (
        findByAttr(targetScopes, ".proto-field-control[data-field]", "data-field", label) ||
        findByAttr(
          targetScopes,
          ".ant-form-item-label [data-field]",
          "data-field",
          label,
          function (el) {
            return !el.closest("th, td");
          }
        )
      );
    }
    if (entry.anchor === "action") {
      return findByAttr(
        targetScopes,
        '[data-operation]:not([data-ignore-anchor="true"])',
        "data-operation",
        label
      );
    }
    return null;
  }

  function placePopupCoords(rect, pw, ph, indexOpen) {
    var vw = window.innerWidth;
    var vh = window.innerHeight;
    if (!rect) {
      var reserveLeft = indexOpen && vw >= 820 ? 344 : 16;
      var reserveBottom = indexOpen ? 16 : 54;
      var fallbackLeft = Math.max(GAP, Math.min(reserveLeft, vw - pw - GAP));
      var fallbackTop = Math.max(GAP, vh - ph - reserveBottom);
      return { top: fallbackTop, left: fallbackLeft };
    }
    var left = rect.right - pw;
    if (left < GAP) left = Math.min(rect.left, vw - pw - GAP);
    left = Math.max(GAP, Math.min(left, vw - pw - GAP));

    var top = rect.bottom + GAP;
    if (top + ph > vh - GAP) {
      var aboveTop = rect.top - GAP - ph;
      if (aboveTop >= GAP) {
        top = aboveTop;
      } else {
        top = Math.max(GAP, vh - ph - GAP);
      }
    }
    return { top: top, left: left };
  }

  function createEl(tag, className, text) {
    var el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined && text !== null) el.textContent = text;
    return el;
  }

  async function init() {
    var resp;
    try {
      resp = await fetch("./mark/notes.md", { cache: "no-store" });
    } catch (_) {
      return;
    }
    async function dismissBody(r) {
      try {
        if (r && r.body && typeof r.body.cancel === "function") {
          await r.body.cancel();
        }
      } catch (_) {}
    }
    if (!resp || !resp.ok || resp.status === 204) {
      await dismissBody(resp);
      return;
    }
    var contentType = (resp.headers.get("content-type") || "").toLowerCase();
    if (contentType.indexOf("text/html") !== -1) {
      await dismissBody(resp);
      return;
    }

    var text;
    try {
      text = await resp.text();
    } catch (_) {
      return;
    }
    var trimmedLower = text.trimStart().toLowerCase();
    if (trimmedLower.indexOf("<!doctype") === 0 || trimmedLower.indexOf("<html") === 0) {
      return;
    }

    var parsed = parseNotes(text);
    if (parsed.entries.length === 0 && parsed.issues.length === 0) {
      return;
    }

    var debug = isDebugMode();
    var markRoot = createEl("div");
    markRoot.id = "proto-mark-root";
    markRoot.setAttribute("data-devcheck-ignore", "true");

    var outlineEl = createEl("div", "pm-outline");
    outlineEl.style.display = "none";
    var badgesLayer = createEl("div", "pm-badges-layer");
    var popupHost = createEl("div", "pm-popup-host");
    var indexHost = createEl("div", "pm-index");
    markRoot.appendChild(outlineEl);
    markRoot.appendChild(badgesLayer);
    markRoot.appendChild(popupHost);
    markRoot.appendChild(indexHost);
    document.body.appendChild(markRoot);

    var state = {
      pageName: "",
      pageEntries: [],
      matches: new Map(),
      openUid: null,
      activeTab: 0,
      indexOpen: false,
      badgesHidden: false,
      lastPopupSig: "",
      lastIndexSig: "",
      warnedMissingSig: "",
      warnedMissingRoot: false,
      rafId: 0,
      isRendering: false,
    };

    function getEntryByUid(uid) {
      for (var i = 0; i < parsed.entries.length; i++) {
        if (parsed.entries[i].uid === uid) return parsed.entries[i];
      }
      return null;
    }

    function openEntry(entry, tabIdx) {
      state.openUid = entry.uid;
      state.activeTab = tabIdx || 0;
      var matchedEl = state.matches.get(entry.uid) || null;
      if (matchedEl && typeof matchedEl.scrollIntoView === "function") {
        var r = matchedEl.getBoundingClientRect();
        if (r.top < 56 || r.bottom > window.innerHeight - 16 || r.left < 0 || r.right > window.innerWidth) {
          matchedEl.scrollIntoView({ block: "center", inline: "nearest" });
        }
      }
      renderAll();
    }

    function updateOverlayPositions() {
      var activeEntry = state.openUid !== null ? getEntryByUid(state.openUid) : null;
      var matchedEl = activeEntry ? state.matches.get(activeEntry.uid) || null : null;
      var rect = matchedEl && isElementVisible(matchedEl) ? matchedEl.getBoundingClientRect() : null;

      if (activeEntry && rect) {
        outlineEl.style.display = "block";
        outlineEl.style.top = rect.top - 2 + "px";
        outlineEl.style.left = rect.left - 2 + "px";
        outlineEl.style.width = rect.width + 4 + "px";
        outlineEl.style.height = rect.height + 4 + "px";
      } else {
        outlineEl.style.display = "none";
      }

      var popupEl = popupHost.firstElementChild;
      if (popupEl && activeEntry) {
        var pw = popupEl.offsetWidth || Math.min(420, window.innerWidth - 16);
        var ph = popupEl.offsetHeight || Math.min(window.innerHeight * 0.7, 560);
        var coords = placePopupCoords(rect, pw, ph, state.indexOpen);
        popupEl.style.top = coords.top + "px";
        popupEl.style.left = coords.left + "px";
      }
    }

    function renderBadges() {
      badgesLayer.textContent = "";
      if (state.badgesHidden) return;
      var controlEntries = state.pageEntries.filter(function (e) {
        return e.anchor !== "page";
      });
      var vw = window.innerWidth;
      var frag = document.createDocumentFragment();
      controlEntries.forEach(function (entry) {
        var el = state.matches.get(entry.uid);
        if (!el || !isElementVisible(el)) return;
        var rect = el.getBoundingClientRect();
        if (!isRectBadgeable(el, rect)) return;

        var btn = createEl(
          "button",
          "pm-badge" + (state.openUid === entry.uid ? " pm-badge-active" : ""),
          entry.id
        );
        btn.type = "button";
        btn.style.top = Math.max(4, rect.top - 8) + "px";
        btn.style.left = Math.min(vw - 26, rect.right - 8) + "px";
        btn.title = entry.id + " " + entry.label + (entry.block ? "（" + entry.block + "）" : "");
        btn.setAttribute("aria-label", "第 " + entry.id + " 条标注：" + entry.label);
        btn.addEventListener("click", function (ev) {
          ev.stopPropagation();
          if (state.openUid === entry.uid) {
            state.openUid = null;
            renderAll();
          } else {
            openEntry(entry, 0);
          }
        });
        frag.appendChild(btn);
      });
      badgesLayer.appendChild(frag);
    }

    function renderPopup() {
      var activeEntry = state.openUid !== null ? getEntryByUid(state.openUid) : null;
      if (!activeEntry) {
        if (state.lastPopupSig !== "") {
          popupHost.textContent = "";
          state.lastPopupSig = "";
        }
        return;
      }

      var matchedEl = state.matches.get(activeEntry.uid) || null;
      var isRendered = Boolean(matchedEl && isElementVisible(matchedEl));
      var cats = activeEntry.categories || [];
      if (state.activeTab >= cats.length) state.activeTab = 0;
      var sig = [activeEntry.uid, state.activeTab, isRendered ? 1 : 0].join(":");

      if (sig === state.lastPopupSig && popupHost.firstElementChild) {
        return;
      }
      state.lastPopupSig = sig;
      popupHost.textContent = "";

      var popup = createEl("div", "pm-popup");
      popup.setAttribute("role", "dialog");
      popup.setAttribute("aria-label", activeEntry.label + " 的说明");

      var head = createEl("div", "pm-popup-head");
      head.appendChild(createEl("span", "pm-popup-id", activeEntry.id));
      head.appendChild(createEl("span", "pm-popup-title", activeEntry.label));
      if (activeEntry.block) {
        var blockTag = createEl("span", "pm-popup-block", activeEntry.block);
        blockTag.title = activeEntry.block;
        head.appendChild(blockTag);
      }
      head.appendChild(
        createEl("span", "pm-popup-anchor", ANCHOR_LABELS[activeEntry.anchor] || activeEntry.anchor)
      );
      if (!isRendered && activeEntry.anchor !== "page") {
        head.appendChild(createEl("span", "pm-popup-unrendered", "当前态未渲染"));
      }
      var closeBtn = createEl("button", "pm-popup-close", "×");
      closeBtn.type = "button";
      closeBtn.setAttribute("aria-label", "关闭");
      closeBtn.addEventListener("click", function () {
        state.openUid = null;
        renderAll();
      });
      head.appendChild(closeBtn);
      popup.appendChild(head);

      if (cats.length > 1) {
        var tabs = createEl("div", "pm-tabs");
        tabs.setAttribute("role", "tablist");
        cats.forEach(function (cat, idx) {
          var tab = createEl(
            "button",
            "pm-tab" + (idx === state.activeTab ? " pm-tab-active" : ""),
            cat.title
          );
          tab.type = "button";
          tab.setAttribute("role", "tab");
          tab.setAttribute("aria-selected", idx === state.activeTab ? "true" : "false");
          tab.addEventListener("click", function () {
            state.activeTab = idx;
            renderPopup();
            updateOverlayPositions();
          });
          tabs.appendChild(tab);
        });
        popup.appendChild(tabs);
      }

      var body = createEl("div", "pm-popup-body");
      var currentCat = cats[state.activeTab] || cats[0] || null;
      if (currentCat && currentCat.items.length > 0) {
        var ul = createEl("ul", "pm-section-list");
        currentCat.items.forEach(function (item) {
          ul.appendChild(createEl("li", "", item));
        });
        body.appendChild(ul);
      } else {
        body.appendChild(createEl("div", "pm-index-empty", "暂无条目内容"));
      }
      popup.appendChild(body);
      popupHost.appendChild(popup);
    }

    function renderIndex() {
      var pageEntries = state.pageEntries;
      var count = pageEntries.length;
      var renderedMask = pageEntries
        .map(function (e) {
          return e.uid + ":" + (state.matches.get(e.uid) ? 1 : 0);
        })
        .join(",");
      var sig = [
        state.pageName,
        state.indexOpen ? 1 : 0,
        state.badgesHidden ? 1 : 0,
        state.openUid === null ? "" : state.openUid,
        parsed.issues.length,
        renderedMask,
      ].join("|");

      if (sig === state.lastIndexSig && indexHost.firstElementChild) {
        return;
      }

      var prevPanel = indexHost.querySelector(".pm-index-panel");
      var prevScrollTop = prevPanel ? prevPanel.scrollTop : 0;

      state.lastIndexSig = sig;
      indexHost.textContent = "";

      if (state.indexOpen) {
        var panel = createEl("div", "pm-index-panel");
        panel.setAttribute("role", "dialog");
        panel.setAttribute("aria-label", "本页备注");
        var head = createEl("div", "pm-index-head");
        head.appendChild(createEl("span", "pm-index-head-title", "本页 " + count + " 条备注"));

        var badgesToggle = createEl(
          "button",
          "pm-badges-toggle",
          state.badgesHidden ? "展示标签" : "隐藏标签"
        );
        badgesToggle.type = "button";
        badgesToggle.addEventListener("click", function () {
          state.badgesHidden = !state.badgesHidden;
          if (state.badgesHidden) state.openUid = null;
          renderAll();
        });
        head.appendChild(badgesToggle);
        panel.appendChild(head);

        if (parsed.issues.length > 0) {
          var issueBox = createEl("div", "pm-issue");
          issueBox.appendChild(
            document.createTextNode("notes.md 有 " + parsed.issues.length + " 处没读懂：")
          );
          parsed.issues.forEach(function (issue) {
            issueBox.appendChild(createEl("div", "", issue));
          });
          panel.appendChild(issueBox);
        }

        var pageRules = pageEntries.filter(function (e) {
          return e.anchor === "page";
        });
        var controls = pageEntries.filter(function (e) {
          return e.anchor !== "page";
        });

        pageRules.forEach(function (note) {
          var sec = createEl("div", "pm-index-section");
          sec.appendChild(createEl("div", "pm-index-group-title", note.id + " · " + note.label));
          (note.categories || []).forEach(function (cat) {
            var noteBlock = createEl("div", "pm-index-note");
            noteBlock.appendChild(createEl("div", "pm-index-note-title", cat.title));
            var ul = createEl("ul", "pm-section-list");
            cat.items.forEach(function (item) {
              ul.appendChild(createEl("li", "", item));
            });
            noteBlock.appendChild(ul);
            sec.appendChild(noteBlock);
          });
          panel.appendChild(sec);
        });

        if (controls.length > 0) {
          var ctrlSec = createEl("div", "pm-index-section");
          controls.forEach(function (entry) {
            var isRendered = Boolean(state.matches.get(entry.uid));
            var itemBtn = createEl(
              "button",
              "pm-index-item" +
                (state.openUid === entry.uid ? " pm-index-item-active" : "") +
                (!isRendered ? " pm-index-item-unrendered" : "")
            );
            itemBtn.type = "button";
            itemBtn.appendChild(createEl("span", "pm-index-num", entry.id));
            var lbl = createEl("span", "pm-index-label", entry.label);
            lbl.title = entry.label + (entry.block ? "（" + entry.block + "）" : "");
            itemBtn.appendChild(lbl);
            if (entry.block) {
              var btag = createEl("span", "pm-index-tag", entry.block);
              btag.title = entry.block;
              itemBtn.appendChild(btag);
            }
            if (!isRendered) {
              itemBtn.appendChild(createEl("span", "pm-index-state", "未渲染"));
            }
            itemBtn.addEventListener("click", function () {
              openEntry(entry, 0);
            });
            ctrlSec.appendChild(itemBtn);
          });
          panel.appendChild(ctrlSec);
        } else if (pageRules.length === 0 && parsed.issues.length === 0) {
          panel.appendChild(createEl("div", "pm-index-empty", "当前页面暂无备注条目"));
        }

        indexHost.appendChild(panel);
        if (prevScrollTop > 0) {
          panel.scrollTop = prevScrollTop;
        }
      }

      var toggleBtn = createEl("button", "pm-index-btn");
      toggleBtn.type = "button";
      if (parsed.issues.length > 0) {
        toggleBtn.appendChild(createEl("span", "pm-index-issue-dot"));
      }
      toggleBtn.appendChild(document.createTextNode("本页 " + count + " 条备注"));
      toggleBtn.addEventListener("click", function () {
        state.indexOpen = !state.indexOpen;
        renderAll();
      });
      indexHost.appendChild(toggleBtn);
    }

    function collectMatches() {
      var pageEl = document.querySelector("#root [data-page]") || document.querySelector("[data-page]");
      if (!pageEl) {
        state.pageName = "";
        state.pageEntries = [];
        state.matches = new Map();
        if (debug && !state.warnedMissingRoot) {
          state.warnedMissingRoot = true;
          console.warn("[Prototype Mark] 页面缺少 [data-page] 属性，已跳过角标挂载。");
        }
        return;
      }

      state.warnedMissingRoot = false;
      var pageName = (pageEl.getAttribute("data-page") || "").trim();
      if (state.pageName !== pageName) {
        state.pageName = pageName;
        state.openUid = null;
        state.activeTab = 0;
        state.indexOpen = false;
        state.warnedMissingSig = "";
      }

      var pageEntries = parsed.entries.filter(function (e) {
        return e.page === pageName;
      });
      state.pageEntries = pageEntries;

      var overs = overlayRoots();
      var scopes = overs.length > 0 ? overs : [pageEl];
      var matches = new Map();
      var unmatched = [];

      pageEntries.forEach(function (entry) {
        if (entry.anchor === "page") return;
        var el = findControlElement(entry, scopes);
        if (el) {
          matches.set(entry.uid, el);
        } else {
          unmatched.push(entry);
        }
      });

      state.matches = matches;

      if (debug && unmatched.length > 0 && overs.length === 0) {
        var missingSig =
          pageName +
          "|" +
          unmatched
            .map(function (e) {
              return e.id;
            })
            .join(",");
        if (missingSig !== state.warnedMissingSig) {
          state.warnedMissingSig = missingSig;
          var summary = unmatched
            .map(function (e) {
              return (
                "(" +
                e.id +
                ", " +
                e.label +
                ", " +
                e.anchor +
                (e.block ? ", " + e.block : "") +
                ")"
              );
            })
            .join("、");
          console.warn("[Prototype Mark][" + pageName + "] 以下条目当前未命中可见 DOM：" + summary);
        }
      }
    }

    function renderAll() {
      if (state.isRendering) return;
      state.isRendering = true;
      try {
        collectMatches();
        if (!state.pageName) {
          badgesLayer.textContent = "";
          popupHost.textContent = "";
          indexHost.textContent = "";
          outlineEl.style.display = "none";
          state.lastPopupSig = "";
          state.lastIndexSig = "";
          return;
        }
        renderBadges();
        renderPopup();
        renderIndex();
        updateOverlayPositions();
      } finally {
        state.isRendering = false;
      }
    }

    function scheduleRender() {
      if (state.rafId) return;
      state.rafId = requestAnimationFrame(function () {
        state.rafId = 0;
        renderAll();
      });
    }

    function scheduleReposition() {
      if (state.rafId) return;
      state.rafId = requestAnimationFrame(function () {
        state.rafId = 0;
        renderBadges();
        updateOverlayPositions();
      });
    }

    var observer = new MutationObserver(function (mutations) {
      if (state.isRendering) return;
      var externalChange = mutations.some(function (m) {
        return m.target !== markRoot && !markRoot.contains(m.target);
      });
      if (externalChange) {
        scheduleRender();
      }
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true,
      attributes: true,
      attributeFilter: ["style", "class", "data-page"],
    });

    window.addEventListener("resize", scheduleReposition);
    window.addEventListener("scroll", scheduleReposition, true);
    window.addEventListener("hashchange", function () {
      state.openUid = null;
      state.activeTab = 0;
      scheduleRender();
    });
    window.addEventListener(
      "keydown",
      function (ev) {
        if (ev.key !== "Escape") return;
        if (state.openUid !== null) {
          ev.stopPropagation();
          if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
          ev.preventDefault();
          state.openUid = null;
          renderAll();
        } else if (state.indexOpen) {
          ev.stopPropagation();
          if (ev.stopImmediatePropagation) ev.stopImmediatePropagation();
          ev.preventDefault();
          state.indexOpen = false;
          renderAll();
        }
      },
      true
    );
    document.addEventListener("pointerdown", function (ev) {
      if (state.openUid === null) return;
      var target = ev.target;
      if (target && target.closest && target.closest(".pm-popup, .pm-badge, .pm-index")) {
        return;
      }
      state.openUid = null;
      renderAll();
    });

    renderAll();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
