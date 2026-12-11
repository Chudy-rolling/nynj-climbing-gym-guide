/* Share button in the header. Phones with a share sheet use it; elsewhere a small menu opens. */
(function () {
  var open = false, copied = false;
  function url() { return location.origin + location.pathname.replace(/index\.html$/, ""); }
  function count(what) { if (window.goatcounter && window.goatcounter.count) window.goatcounter.count({ path: "share-" + what, title: "Shared: " + what, event: true }); }
  function rerender() { if (window.dcRender) window.dcRender(); }
  var touch = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;

  window.siteShare = function () {
    var u = encodeURIComponent(url()), t = encodeURIComponent(document.title);
    return {
      open: open, expanded: open ? "true" : "false",
      toggle: function () {
        if (!open && touch && navigator.share) {
          navigator.share({ title: document.title, url: url() }).then(function () { count("phone"); }).catch(function () {});
          return;
        }
        open = !open; copied = false; rerender();
      },
      copy: function () {
        var done = function () { copied = true; count("copy"); rerender(); };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url()).then(done, done);
        else { var i = document.createElement("textarea"); i.value = url(); document.body.appendChild(i); i.select(); try { document.execCommand("copy"); } catch (e) {} i.remove(); done(); }
      },
      copyLabel: copied ? "Copied!" : "Copy link",
      sites: [
        { id: "reddit", label: "Reddit", href: "https://www.reddit.com/submit?url=" + u + "&title=" + t },
        { id: "x", label: "X", href: "https://twitter.com/intent/tweet?url=" + u + "&text=" + t },
        { id: "facebook", label: "Facebook", href: "https://www.facebook.com/sharer/sharer.php?u=" + u },
        { id: "whatsapp", label: "WhatsApp", href: "https://wa.me/?text=" + t + "%20" + u }
      ]
    };
  };
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("[data-share]");
    if (a) { count(a.getAttribute("data-share")); return; }
    // Close the menu when clicking anywhere outside it or its button.
    if (open && !(e.target.closest && (e.target.closest(".sharebox") || e.target.closest("[aria-expanded]")))) { open = false; rerender(); }
  });
  document.addEventListener("keydown", function (e) { if (open && e.key === "Escape") { open = false; rerender(); } });
})();
