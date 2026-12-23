/* Visit and click counting with GoatCounter (no cookies, no personal data). */
(function () {
  var CODE = "nynj-climbing";
  // Owner's own visits: open any page with ?notrack once per browser to stop counting it (?track to undo).
  var p = new URLSearchParams(location.search), skip = false;
  try {
    if (p.has("notrack")) localStorage.setItem("skipgc", "t");
    if (p.has("track")) localStorage.removeItem("skipgc");
    skip = localStorage.getItem("skipgc") === "t";
  } catch (e) {}
  if (p.has("notrack") || p.has("track")) {
    var msg = document.createElement("div");
    msg.textContent = skip ? "This browser is no longer counted in the site's visit stats." : "This browser is counted in the site's visit stats again.";
    msg.setAttribute("role", "status");
    msg.style.cssText = "position:fixed;left:50%;bottom:20px;transform:translateX(-50%);z-index:99;background:#3B5020;color:#F4F7EE;padding:10px 16px;border-radius:8px;font:700 14px 'Atkinson Hyperlegible',sans-serif";
    document.addEventListener("DOMContentLoaded", function () { document.body.appendChild(msg); setTimeout(function () { msg.remove(); }, 5000); });
  }
  if (skip) return;
  var s = document.createElement("script");
  s.async = true;
  s.src = "https://gc.zgo.at/count.js";
  s.setAttribute("data-goatcounter", "https://" + CODE + ".goatcounter.com/count");
  document.head.appendChild(s);

  function send(name, title) {
    if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: name, title: title || name, event: true });
  }
  // Clicks worth knowing about: gym and event source links, the language switch, the Contact button.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a, button");
    if (!a) return;
    var text = (a.textContent || "").trim();
    var lang = window.siteLang || "en";
    if (a.hasAttribute("data-lang-toggle")) return send("switch-language-to-" + (lang === "zh" ? "en" : "zh"));
    if (/goatcounter/.test(a.href || "") || a.hasAttribute("data-share")) return;
    if (a.target === "_blank" && a.href) {
      var card = a.closest("div");
      var where = location.pathname.indexOf("calendar") > -1 ? "calendar" : location.pathname.indexOf("/gyms/") > -1 ? "gym" : "map";
      var label = "";
      var gymName = where === "gym" ? document.querySelector("h1") : where === "map" ? document.querySelector(".card div[style*='font-size: 22px']") : card && card.querySelector("b");
      if (gymName) label = gymName.textContent.trim();
      return send("outbound-" + where + "-" + (label || a.hostname), "Opened gym site: " + (label || a.hostname));
    }
    if (/^(Contact|联系我们)$/.test(text) && !/contact/.test(location.pathname)) return send("click-contact-button", "Clicked Contact in header");
  }, true);
})();
