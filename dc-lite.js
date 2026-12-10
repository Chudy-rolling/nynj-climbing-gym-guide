/* dc-lite: renders the site's page templates (<x-dc> markup + a Component class). */
(function () {
  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(patch) {
      const p = typeof patch === "function" ? patch(this.state, this.props) : patch;
      Object.assign(this.state, p || {});
      if (this._render) this._render();
    }
  }
  window.DCLogic = DCLogic;

  const ONE = /^\s*\{\{\s*([^}]*?)\s*\}\}\s*$/;
  const ANY = /\{\{\s*([^}]*?)\s*\}\}/g;
  const EVT = { onclick: "click", onchange: "input", oninput: "input", onsubmit: "submit", onmouseenter: "mouseenter", onmouseleave: "mouseleave", onfocus: "focus", onblur: "blur", onkeydown: "keydown" };

  function look(expr, scope) {
    if (expr === "true") return true;
    if (expr === "false") return false;
    if (expr === "null") return null;
    if (/^-?\d+(\.\d+)?$/.test(expr)) return Number(expr);
    let v = scope;
    for (const k of expr.split(".")) { if (v == null) return undefined; v = v[k]; }
    return v;
  }
  const str = v => (v == null || v === false) ? "" : String(v);

  // Build a fresh virtual DOM fragment (real nodes, detached) from template + scope.
  function build(tpl, scope, out) {
    for (const n of tpl.childNodes) {
      if (n.nodeType === 3) { out.push(document.createTextNode(n.nodeValue.replace(ANY, (_, e) => str(look(e, scope))))); continue; }
      if (n.nodeType !== 1) continue;
      const tag = n.localName;
      if (tag === "sc-for") {
        const list = look((n.getAttribute("list").match(ONE) || [])[1] || "", scope) || [];
        const as = n.getAttribute("as") || "item";
        list.forEach((item, i) => build(n, Object.assign(Object.create(scope), { [as]: item, $index: i }), out));
        continue;
      }
      if (tag === "sc-if") {
        if (look((n.getAttribute("value").match(ONE) || [])[1] || "", scope)) build(n, scope, out);
        continue;
      }
      const el = n.namespaceURI === "http://www.w3.org/1999/xhtml" ? document.createElement(tag) : document.createElementNS(n.namespaceURI, n.tagName);
      el._h = {};
      for (const a of n.attributes) {
        if (a.name.startsWith("hint-")) continue;
        const ev = EVT[a.name.toLowerCase()];
        const m = a.value.match(ONE);
        if (ev && m) { const f = look(m[1], scope); if (typeof f === "function") el._h[ev] = f; continue; }
        el.setAttribute(a.name, a.value.replace(ANY, (_, e) => str(look(e, scope))));
      }
      const kids = [];
      build(n.content || n, scope, kids);
      kids.forEach(k => el.appendChild(k));
      out.push(el);
    }
    return out;
  }

  function bind(el) {
    if (el._bound) return;
    el._bound = {};
  }
  function setHandlers(el, h) {
    el._h = h || {};
    el._bound = el._bound || {};
    for (const ev in el._h) {
      if (el._bound[ev]) continue;
      el._bound[ev] = true;
      el.addEventListener(ev, e => { const f = el._h[ev]; if (f) { if (ev === "submit") e.preventDefault(); f(e); } });
    }
  }

  // Patch live DOM node `a` to match freshly built node `b`.
  function morph(a, b) {
    if (a.nodeType === 3) { if (a.nodeValue !== b.nodeValue) a.nodeValue = b.nodeValue; return; }
    for (const at of Array.from(a.attributes)) if (!b.hasAttribute(at.name)) a.removeAttribute(at.name);
    for (const at of b.attributes) if (a.getAttribute(at.name) !== at.value) a.setAttribute(at.name, at.value);
    if (a.localName === "input" && b.hasAttribute("value") && a.value !== b.getAttribute("value") && document.activeElement !== a) a.value = b.getAttribute("value");
    setHandlers(a, b._h);
    morphKids(a, b);
  }
  function same(a, b) { return a.nodeType === b.nodeType && (a.nodeType === 3 || a.tagName === b.tagName); }
  function morphKids(a, b) {
    const bk = Array.from(b.childNodes);
    let ak = Array.from(a.childNodes);
    bk.forEach((n, i) => {
      const cur = a.childNodes[i];
      if (!cur) { a.appendChild(adopt(n)); return; }
      if (same(cur, n)) morph(cur, n); else a.replaceChild(adopt(n), cur);
    });
    while (a.childNodes.length > bk.length) a.removeChild(a.lastChild);
  }
  function adopt(n) {
    if (n.nodeType === 1) { setHandlers(n, n._h); n.querySelectorAll("*").forEach(c => setHandlers(c, c._h)); }
    return n;
  }

  window.addEventListener("DOMContentLoaded", () => {
    const host = document.getElementById("dc-tpl");
    const tpl = host;
    const helmet = tpl.content.querySelector("helmet");
    if (helmet) helmet.remove();
    const helm = helmet ? helmet.cloneNode(true) : null;
    if (helm) Array.from(helm.childNodes).forEach(n => document.head.appendChild(document.importNode(n, true)));
    const root = document.createElement("div");
    root.id = "dc-root";
    host.replaceWith(root);
    const C = window.Component;
    const comp = new C({});
    const render = () => {
      const fresh = document.createElement("div");
      build(tpl.content, comp.renderVals(), []).forEach(n => fresh.appendChild(n));
      if (window.dcTranslate) window.dcTranslate(fresh);
      morphKids(root, fresh);
      if (window.dcAfterRender) window.dcAfterRender(root);
    };
    comp._render = render;
    window.dcRender = render;
    render();
    if (comp.componentDidMount) comp.componentDidMount();
  });
})();
