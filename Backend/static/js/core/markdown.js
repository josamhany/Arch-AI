/* =====================================================================
   markdown.js — Zero-innerHTML, XSS-safe DOM markdown renderer
   ===================================================================== */

import { clear, h } from "./dom.js";

function appendInline(parent, text) {
  // Parse **bold**, *italic*, `code`, and [label](https://...) safely
  const tokenRegex = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\(https?:\/\/[^)]+\))/g;
  let lastIndex = 0;
  let match;

  while ((match = tokenRegex.exec(text)) !== null) {
    if (match.index > lastIndex) {
      parent.appendChild(document.createTextNode(text.slice(lastIndex, match.index)));
    }
    const token = match[0];
    if (token.startsWith("**") && token.endsWith("**")) {
      parent.appendChild(h("strong", {}, token.slice(2, -2)));
    } else if (token.startsWith("*") && token.endsWith("*")) {
      parent.appendChild(h("em", {}, token.slice(1, -1)));
    } else if (token.startsWith("`") && token.endsWith("`")) {
      parent.appendChild(h("code", {}, token.slice(1, -1)));
    } else if (token.startsWith("[")) {
      const m = /^\[([^\]]+)\]\((https?:\/\/[^)]+)\)$/.exec(token);
      if (m) {
        parent.appendChild(
          h("a", { href: m[2], target: "_blank", rel: "noopener noreferrer" }, m[1])
        );
      } else {
        parent.appendChild(document.createTextNode(token));
      }
    }
    lastIndex = tokenRegex.lastIndex;
  }

  if (lastIndex < text.length) {
    parent.appendChild(document.createTextNode(text.slice(lastIndex)));
  }
}

export function renderMarkdown(container, mdText) {
  clear(container);
  container.classList.add("md-body");
  const lines = String(mdText || "").replace(/\r\n/g, "\n").split("\n");

  let inCode = false;
  let codeLines = [];
  let listEl = null;

  const flushList = () => {
    if (listEl) {
      container.appendChild(listEl);
      listEl = null;
    }
  };

  for (const line of lines) {
    if (line.trim().startsWith("```")) {
      flushList();
      if (!inCode) {
        inCode = true;
        codeLines = [];
      } else {
        inCode = false;
        container.appendChild(h("pre", {}, h("code", {}, codeLines.join("\n"))));
      }
      continue;
    }

    if (inCode) {
      codeLines.push(line);
      continue;
    }

    const trimmed = line.trim();
    if (!trimmed) {
      flushList();
      continue;
    }

    if (trimmed.startsWith("### ")) {
      flushList();
      const el = h("h3");
      appendInline(el, trimmed.slice(4));
      container.appendChild(el);
    } else if (trimmed.startsWith("## ")) {
      flushList();
      const el = h("h2");
      appendInline(el, trimmed.slice(3));
      container.appendChild(el);
    } else if (trimmed.startsWith("# ")) {
      flushList();
      const el = h("h1");
      appendInline(el, trimmed.slice(2));
      container.appendChild(el);
    } else if (/^[-*]\s+/.test(trimmed)) {
      if (!listEl || listEl.tagName !== "UL") {
        flushList();
        listEl = h("ul");
      }
      const li = h("li");
      appendInline(li, trimmed.replace(/^[-*]\s+/, ""));
      listEl.appendChild(li);
    } else if (/^\d+\.\s+/.test(trimmed)) {
      if (!listEl || listEl.tagName !== "OL") {
        flushList();
        listEl = h("ol");
      }
      const li = h("li");
      appendInline(li, trimmed.replace(/^\d+\.\s+/, ""));
      listEl.appendChild(li);
    } else {
      flushList();
      const p = h("p");
      appendInline(p, trimmed);
      container.appendChild(p);
    }
  }

  flushList();
  if (inCode && codeLines.length > 0) {
    container.appendChild(h("pre", {}, h("code", {}, codeLines.join("\n"))));
  }
}
