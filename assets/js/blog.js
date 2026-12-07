/* Blog: solo el boton de tema y recordar el idioma elegido (misma clave que main.js). */
(function () {
  var root = document.documentElement;
  var btn = document.getElementById("themeToggle");
  function sync() {
    if (btn) btn.setAttribute("aria-pressed", String(root.getAttribute("data-theme") === "dark"));
  }
  sync();
  if (btn) {
    btn.addEventListener("click", function () {
      var t = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      root.setAttribute("data-theme", t);
      try { localStorage.setItem("favio-theme", t); } catch (e) {}
      sync();
    });
  }
  document.querySelectorAll(".lang-toggle__opt").forEach(function (a) {
    a.addEventListener("click", function () {
      try { localStorage.setItem("favio-lang", a.getAttribute("hreflang")); } catch (e) {}
    });
  });
})();
