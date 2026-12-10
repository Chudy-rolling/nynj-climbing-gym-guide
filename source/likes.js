/* Likes: one per browser, counted in GoatCounter as the event "like".
   Pages call window.siteLike("card" | "bar") from their render; the text is translated by i18n.js. */
(function () {
  var COUNTER = "https://nynj-climbing.goatcounter.com/counter/like.json";
  var liked = false, count = null;
  try { liked = localStorage.getItem("liked") === "1"; } catch (e) {}

  function others() { return Math.max((count || 0) - 1, 0); }
  window.siteLike = function (kind) {
    var on = liked, card = kind === "card";
    var sub, label, cnt = "";
    if (card) {
      label = on ? "Thanks!" : "Like";
      if (on) sub = others() > 0 ? "You and " + others() + " other climbers liked this." : "Thanks for the encouragement!";
      else sub = "A like tells me it's worth keeping up." + (count ? " " + count + (count === 1 ? " climber" : " climbers") + " liked it so far." : "");
    } else {
      label = on ? "Liked. Thank you!" : "Like";
      if (count) cnt = count + (count === 1 ? " climber liked this" : " climbers liked this");
    }
    return {
      label: label, sub: sub, count: cnt, pressed: on ? "true" : "false",
      fill: on ? "#E46F9B" : "none", stroke: on ? "#E46F9B" : "currentColor",
      style: (card
        ? "display: inline-flex; align-items: center; gap: 8px; flex-shrink: 0; min-height: 36px; padding: 0 16px; border-radius: 999px; border: 1.5px solid #3B5020; font: inherit; font-size: 14px; font-weight: 700; "
        : "display: inline-flex; align-items: center; gap: 8px; min-height: 40px; padding: 0 18px; border-radius: 999px; border: 1.5px solid #3B5020; font: inherit; font-size: 15px; font-weight: 700; ")
        + (on ? "background: #FFFFFF; color: #3B5020; cursor: default" : "background: #3B5020; color: #F4F7EE; cursor: pointer"),
      toggle: function () {
        if (liked) return; // one like per browser
        liked = true;
        try { localStorage.setItem("liked", "1"); } catch (e) {}
        if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: "like", title: "Liked the site", event: true });
        count = (count || 0) + 1;
        if (window.dcRender) window.dcRender();
      }
    };
  };

  fetch(COUNTER).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (!j) return;
    var c = parseInt(String(j.count).replace(/[^\d]/g, ""), 10);
    if (c > 0) { count = Math.max(c, liked ? 1 : 0); if (window.dcRender) window.dcRender(); }
  }).catch(function () {});
})();
