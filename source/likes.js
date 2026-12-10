/* "Found this useful?" like bar at the bottom of every page. Likes are counted in GoatCounter. */
(function () {
  var COUNTER = "https://nynj-climbing.goatcounter.com/counter/like.json";
  var TXT = {
    en: { ask: "Found this guide useful? A like tells me it's worth keeping up.", btn: "Like", done: "Liked. Thank you!", n: function (c) { return c === 1 ? "1 climber liked this" : c + " climbers liked this"; } },
    zh: { ask: "觉得这份指南有用？点个赞，鼓励我继续更新。", btn: "点赞", done: "已点赞，谢谢你！", n: function (c) { return c + " 位岩友点了赞"; } }
  };
  var liked = false, count = null, bar;
  try { liked = localStorage.getItem("liked") === "1"; } catch (e) {}

  function heart(filled) {
    return '<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="' + (filled ? "#E46F9B" : "none") + '" stroke="' + (filled ? "#E46F9B" : "currentColor") + '" stroke-width="2.2" stroke-linejoin="round"><path d="M12 20.5s-7.5-4.6-9.3-9.4C1.4 7.4 3.6 4 7.1 4c2 0 3.7 1.1 4.9 2.8C13.2 5.1 14.9 4 16.9 4c3.5 0 5.7 3.4 4.4 7.1-1.8 4.8-9.3 9.4-9.3 9.4z"/></svg>';
  }
  function draw() {
    var t = TXT[window.siteLang === "zh" ? "zh" : "en"];
    bar.innerHTML =
      '<p style="margin:0;font-size:15px;line-height:1.45">' + t.ask + "</p>" +
      '<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;justify-content:center">' +
      '<button type="button" id="like-btn" aria-pressed="' + liked + '" ' + (liked ? "disabled " : "") +
      'style="display:inline-flex;align-items:center;gap:8px;min-height:40px;padding:0 18px;border-radius:999px;border:1.5px solid #3B5020;font:inherit;font-size:15px;font-weight:700;cursor:' + (liked ? "default" : "pointer") + ";" +
      (liked ? "background:#FFFFFF;color:#3B5020" : "background:#3B5020;color:#F4F7EE") + '">' + heart(liked) + (liked ? t.done : t.btn) + "</button>" +
      (count ? '<span role="status" style="font-size:14px;color:#586B3A">' + t.n(count) + "</span>" : "") +
      "</div>";
    var b = document.getElementById("like-btn");
    if (b && !liked) b.addEventListener("click", like);
  }
  function like() {
    liked = true;
    try { localStorage.setItem("liked", "1"); } catch (e) {}
    if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: "like", title: "Liked the site", event: true });
    count = (count || 0) + 1;
    draw();
  }
  function load() {
    fetch(COUNTER).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j) return;
      var c = parseInt(String(j.count).replace(/[^\d]/g, ""), 10);
      if (c > 0) { count = Math.max(c, liked ? 1 : 0); draw(); }
    }).catch(function () {});
  }
  document.addEventListener("DOMContentLoaded", function () {
    bar = document.createElement("section");
    bar.setAttribute("aria-label", "Like this guide");
    bar.style.cssText = "max-width:1184px;margin:8px auto 40px;padding:22px 24px;box-sizing:border-box;border-top:1px solid #DDE3CF;display:flex;flex-direction:column;align-items:center;gap:12px;text-align:center;color:#3B5020;font-family:'Atkinson Hyperlegible','PingFang SC',sans-serif";
    document.body.appendChild(bar);
    draw();
    load();
  });
  // Redraw in the new language after the switch.
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("[data-lang-toggle]")) setTimeout(function () { if (bar) draw(); }, 0);
  });
})();
