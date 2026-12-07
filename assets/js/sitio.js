/* ============================================================
   faviofm.com · portada v9
   tema · idioma · nav · entradas · pestañas de casos · oficina jugable
   ============================================================ */
(function () {
  "use strict";
  var doc = document.documentElement;
  var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var EN = (doc.getAttribute("lang") || "es").slice(0, 2) === "en";
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  /* ---------- Tema ---------- */
  function setupTheme() {
    var btn = $("#themeToggle");
    function sync() { if (btn) btn.setAttribute("aria-pressed", String(doc.getAttribute("data-theme") === "dark")); }
    sync();
    if (!btn) return;
    btn.addEventListener("click", function () {
      var t = doc.getAttribute("data-theme") === "dark" ? "light" : "dark";
      doc.setAttribute("data-theme", t);
      try { localStorage.setItem("favio-theme", t); } catch (e) {}
      sync();
    });
  }

  /* ---------- Idioma: cada idioma tiene su URL; aquí solo se recuerda la elección ---------- */
  function setupLang() {
    $$(".lang-toggle__opt").forEach(function (a) {
      a.addEventListener("click", function () { try { localStorage.setItem("favio-lang", a.getAttribute("data-lang")); } catch (e) {} });
    });
  }

  /* ---------- Nav y barra de progreso ---------- */
  function setupScroll() {
    var nav = $("#nav"), bar = $("#scrollProgress"), ticking = false;
    function upd() {
      var y = window.scrollY, h = document.body.scrollHeight - window.innerHeight;
      if (nav) nav.classList.toggle("is-scrolled", y > 8);
      if (bar) bar.style.transform = "scaleX(" + (h > 0 ? Math.min(1, y / h) : 0) + ")";
      ticking = false;
    }
    window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(upd); } }, { passive: true });
    upd();
  }

  /* ---------- Entradas: .on al entrar en pantalla (una sola vez) ---------- */
  function onVisible(el, fn, threshold) {
    if (!("IntersectionObserver" in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { io.disconnect(); fn(); } });
    }, { threshold: threshold || 0.18 });
    io.observe(el);
  }
  function setupEntradas() {
    var fig = $("#heroFig");
    var hero = $(".hero");
    setTimeout(function () { if (fig) fig.classList.add("on"); if (hero) hero.classList.add("on"); }, 80);
    $$("[data-on]").forEach(function (s) { onVisible(s, function () { s.classList.add("on"); }); });
  }

  /* ---------- Casos: pestañas con URL; rotan cada 8 s hasta que alguien las toque ---------- */
  function setupTabs() {
    var tabs = $$("#caseTabs .tab");
    if (!tabs.length) return;
    var order = tabs.map(function (t) { return t.getAttribute("data-case"); });
    var cur = (tabs.filter(function (t) { return t.classList.contains("is-act"); })[0] || tabs[0]).getAttribute("data-case");
    // en móvil los casos son tarjetas apiladas (CSS): rotar no tiene sentido y movería la página
    var auto = !reduce && !matchMedia("(max-width: 720px)").matches, seen = false, timer = 0;
    if (matchMedia("(max-width: 720px)").matches) {
      // sin pestañas visibles, los paneles dejan de ser tabpanel para el lector de pantalla
      $$("#casos .panel").forEach(function (p) { p.removeAttribute("role"); p.removeAttribute("aria-labelledby"); p.hidden = false; });
      return;
    }

    function pick(k, focus) {
      cur = k;
      tabs.forEach(function (t) {
        var on = t.getAttribute("data-case") === k;
        t.classList.toggle("is-act", on);
        t.classList.toggle("is-run", on && auto && seen);
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
        var p = document.getElementById("panel-" + t.getAttribute("data-case"));
        if (p) p.hidden = !on;
        if (on && focus) t.focus();
      });
    }
    function stop() {
      if (!auto) return;
      auto = false; clearInterval(timer);
      tabs.forEach(function (t) { t.classList.remove("is-run"); });
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { stop(); pick(t.getAttribute("data-case")); });
      t.addEventListener("keydown", function (e) {
        var n = null;
        if (e.key === "ArrowRight") n = (i + 1) % order.length;
        else if (e.key === "ArrowLeft") n = (i - 1 + order.length) % order.length;
        else if (e.key === "Home") n = 0;
        else if (e.key === "End") n = order.length - 1;
        if (n === null) return;
        e.preventDefault(); stop(); pick(order[n], true);
      });
    });
    var list = $("#caseTabs");
    list.addEventListener("mouseenter", stop);
    list.addEventListener("focusin", stop);
    onVisible($("#casos"), function () {
      seen = true; pick(cur);
      if (!auto) return;
      timer = setInterval(function () { if (!document.hidden) pick(order[(order.indexOf(cur) + 1) % order.length]); }, 8000);
    });
  }

  /* ---------- Oficina: Favio camina entre los puestos; cada puesto abre su caso ---------- */
  function setupOffice() {
    var office = $("#office"), stage = $("#officeStage"), dataEl = $("#officeData");
    if (!office || !stage || !dataEl) return;
    var start = $("#officeStart"), live = $("#officeLive");
    var D = JSON.parse(dataEl.textContent), W = 1200, RET = 2;
    var L = EN ? 1 : 0;

    // --- la rejilla de Oficina Virtual: homografía + corrección suave cada 3 baldosas (mapa.json) ---
    var REJ = D.rej, PASO = 3;
    function base(i, j) { var h = REJ.h, w = h[6] * i + h[7] * j + 1; return [(h[0] * i + h[1] * j + h[2]) / w, (h[3] * i + h[4] * j + h[5]) / w]; }
    function corr(i, j) {
      var ci = Math.floor(i / PASO), cj = Math.floor(j / PASO), fi = i / PASO - ci, fj = j / PASO - cj;
      function v(a, b) { return REJ.d[(a * PASO) + "," + (b * PASO)] || [0, 0]; }
      var p00 = v(ci, cj), p10 = v(ci + 1, cj), p01 = v(ci, cj + 1), p11 = v(ci + 1, cj + 1);
      return [0, 1].map(function (k) { return p00[k] * (1 - fi) * (1 - fj) + p10[k] * fi * (1 - fj) + p01[k] * (1 - fi) * fj + p11[k] * fi * fj; });
    }
    function ida(i, j) { var b = base(i, j), c = corr(i, j); return [b[0] + c[0], b[1] + c[1]]; }
    function alEscenario(i, j) { var p = ida(i + 0.5, j + 0.5); return { x: p[0] * D.S + D.OX, y: p[1] * D.S + D.OY }; }
    function aCasilla(x, y) { // inversa numérica (Newton), como en Oficina Virtual
      x = (x - D.OX) / D.S; y = (y - D.OY) / D.S;
      var h = REJ.h, det = h[0] * h[4] - h[1] * h[3];
      var i = (h[4] * (x - h[2]) - h[1] * (y - h[5])) / det, j = (-h[3] * (x - h[2]) + h[0] * (y - h[5])) / det;
      for (var k = 0; k < 12; k++) {
        var f = ida(i, j), a = ida(i + 0.01, j), b = ida(i, j + 0.01);
        var J = [(a[0] - f[0]) / 0.01, (b[0] - f[0]) / 0.01, (a[1] - f[1]) / 0.01, (b[1] - f[1]) / 0.01], dt = J[0] * J[3] - J[1] * J[2];
        if (!dt) break;
        var ex = x - f[0], ey = y - f[1];
        i += (J[3] * ex - J[1] * ey) / dt; j += (-J[2] * ex + J[0] * ey) / dt;
        if (Math.abs(ex) + Math.abs(ey) < 0.01) break;
      }
      return [Math.floor(i), Math.floor(j)];
    }
    var libre = {}, muro = {};
    D.libres.forEach(function (k) { libre[k] = true; });
    (D.muros || []).forEach(function (m) { var p = m.split("|"); muro[p[0] + "|" + p[1]] = muro[p[1] + "|" + p[0]] = true; });
    function cruza(a, b) { return !muro[a.join(",") + "|" + b.join(",")]; }
    // ocupada: alguien está parado ahí o ya va entrando a esa baldosa
    function ocupada(k, menos) {
      return gente().some(function (o) { return o !== menos && (o.cas.join(",") === k || o.sig === k); });
    }
    function gente() {
      var g = (typeof yo === "undefined" || !yo ? [] : [yo]).concat(typeof agentes === "undefined" ? [] : agentes);
      if (typeof mascota !== "undefined" && mascota) g.push(mascota);
      return g;
    }

    // camino más corto por baldosas libres (8 direcciones, sin cortar esquinas)
    function camino(desde, hasta, pj) {
      var k0 = desde.join(","), kf = hasta.join(","), prev = {}, cola = [desde];
      prev[k0] = null;
      while (cola.length) {
        var c = cola.shift(), kc = c.join(",");
        if (kc === kf) break;
        for (var di = -1; di <= 1; di++) for (var dj = -1; dj <= 1; dj++) {
          if (!di && !dj) continue;
          var n = [c[0] + di, c[1] + dj], kn = n.join(",");
          if (!libre[kn] || kn in prev) continue;
          if (pj && kn !== kf && ocupada(kn, pj)) continue; // se rodea a quien está parado
          var ca = [c[0] + di, c[1]], cb = [c[0], c[1] + dj];
          if (di && dj && !(libre[ca.join(",")] && libre[cb.join(",")] && cruza(c, ca) && cruza(ca, n) && cruza(c, cb) && cruza(cb, n))) continue;
          if (!cruza(c, n)) continue;
          prev[kn] = c; cola.push(n);
        }
      }
      if (!(kf in prev)) return null;
      var out = [], k = kf;
      while (k !== k0) { out.unshift(k.split(",").map(Number)); k = prev[k].join(","); }
      return out;
    }
    function alcanzables(desde) {
      var vis = {}, cola = [desde]; vis[desde.join(",")] = true;
      while (cola.length) {
        var c = cola.shift();
        [[1, 0], [-1, 0], [0, 1], [0, -1]].forEach(function (d) {
          var n = [c[0] + d[0], c[1] + d[1]], k = n.join(",");
          if (libre[k] && !vis[k] && cruza(c, n)) { vis[k] = true; cola.push([c[0] + d[0], c[1] + d[1]]); }
        });
      }
      return Object.keys(vis).map(function (k) { return k.split(",").map(Number); });
    }

    // --- personajes ---
    function crearPJ(clave, boton) {
      var p = D.pj[clave], el = document.createElement(boton ? "button" : "span");
      el.className = "office__pj" + (boton ? "" : " office__pj--favio");
      if (boton) el.type = "button";
      el.style.width = p.fw + "px"; el.style.height = p.fh + "px";
      el.style.backgroundImage = "url(" + (EN ? "../" : "") + "assets/img/oficina/pj-" + clave + ".webp)";
      el.style.backgroundSize = (p.fw * 8) + "px " + p.fh + "px";
      el.style.transformOrigin = p.ax + "px 100%";
      stage.appendChild(el);
      return { el: el, p: p, clave: clave };
    }
    function pose(pj, f, x, y, flip, esc) {
      esc = esc || 1;
      pj.el.style.backgroundPosition = (-pj.p.fw * f) + "px 0";
      pj.el.style.transform = "translate(" + (x - pj.p.ax) + "px," + (y - pj.p.fh) + "px) scale(" + (flip ? -esc : esc) + "," + esc + ")";
      pj.el.style.zIndex = String(profundidad(x, y));
    }
    // delante de un mueble si los pies quedan por debajo de su línea de apoyo en el piso, en esa misma x
    function profundidad(x, y) {
      var z = y;
      D.tapas.forEach(function (t) {
        var b = t[1];
        if (x < b[0][0] || x > b[b.length - 1][0]) return;
        for (var k = 1; k < b.length; k++) if (x <= b[k][0]) {
          var a = b[k - 1], c = b[k], yb = c[0] === a[0] ? Math.max(a[1], c[1]) : a[1] + (c[1] - a[1]) * (x - a[0]) / (c[0] - a[0]);
          if (y >= yb - 2) z = Math.max(z, t[0] + 1);
          return;
        }
      });
      return Math.round(z);
    }

    // --- la gente: todos de pie; caminan por las baldosas libres ---
    var todas = D.libres.map(function (k) { return k.split(",").map(Number); });
    function cercana(lista, x, y, evitar) {
      var mejor = null, md = 1e9;
      lista.forEach(function (c) {
        if (evitar && evitar[c.join(",")]) return;
        var s = alEscenario(c[0], c[1]), d = Math.hypot(s.x - x, s.y - y);
        if (d < md) { md = d; mejor = c; }
      });
      return mejor;
    }
    var p0 = alEscenario(D.inicio[0], D.inicio[1]);
    var cas0 = cercana(todas, p0.x, p0.y), mundo = alcanzables(cas0);
    function caminante(pj, cas) {
      var s = alEscenario(cas[0], cas[1]);
      pj.x = s.x; pj.y = s.y; pj.cas = cas; pj.ruta = []; pj.frente = true; pj.flip = false; pj.t = Math.random(); pj.alLlegar = null;
      pj.sig = null; pj.espera = 0; pj.meta = null;
      return pj;
    }
    var yo = caminante(crearPJ("favio", false), cas0);
    var usadas = {}; usadas[cas0.join(",")] = true;

    var tag = document.createElement("span"); tag.className = "office__tag"; stage.appendChild(tag);
    var agentes = [];
    agentes = Object.keys(D.ag).map(function (c) {
      var a = D.ag[c], silla = a.mira ? { x: a.mira[0], y: a.mira[1] } : { x: a.pt[0], y: a.pt[1] };
      var casa = cercana(mundo, a.pt[0], a.pt[1], usadas); usadas[casa.join(",")] = true;
      var pj = caminante(crearPJ(c, true), casa);
      pj.a = a; pj.casa = casa; pj.silla = silla;
      mirarA(pj, silla); // en su puesto, mirando su mueble
      pj.el.setAttribute("aria-label", (EN ? "Talk to " : "Conversar con ") + a.nom[L]);
      pj.el.addEventListener("mouseenter", function () { tag.textContent = a.nom[L]; pj.conTag = true; tag.classList.add("is-on"); });
      pj.el.addEventListener("mouseleave", function () { pj.conTag = false; tag.classList.remove("is-on"); });
      pj.el.addEventListener("click", function (e) { e.stopPropagation(); play(); irA(pj); });
      return pj;
    });
    var porClave = {}; agentes.forEach(function (a) { porClave[a.clave] = a; });

    function mirarA(pj, otro) {
      pj.frente = otro.y >= pj.y - 4;
      pj.flip = pj.frente ? otro.x < pj.x : otro.x > pj.x;
    }
    function ir(pj, cas, alLlegar) {
      // si va a mitad de un paso, el camino sale de la baldosa a la que está entrando
      var desde = pj.sig ? pj.sig.split(",").map(Number) : pj.cas;
      var r = camino(desde, cas, pj) || camino(desde, cas);
      if (!r) return false;
      if (pj.sig) r.unshift(desde);
      pj.ruta = r; pj.alLlegar = alLlegar || null; pj.meta = cas; pj.espera = 0;
      if (!r.length) { var f = pj.alLlegar; pj.alLlegar = null; if (f) f(); }
      return true;
    }
    // una baldosa libre junto a alguien (no la suya ni la de otro que esté quieto ahí)
    function junto(pj, quien) {
      var evitar = {};
      gente().forEach(function (o) { if (o !== quien) { evitar[(o.ruta.length ? o.ruta[o.ruta.length - 1] : o.cas).join(",")] = true; evitar[o.cas.join(",")] = true; } });
      evitar[pj.cas.join(",")] = true;
      var c = pj.cas;
      var vecinas = mundo.filter(function (v) { return Math.abs(v[0] - c[0]) <= 1 && Math.abs(v[1] - c[1]) <= 1 && !evitar[v.join(",")] && cruza(c, v) && cruza(c, [v[0], c[1]]) && cruza(c, [c[0], v[1]]); });
      return cercana(vecinas.length ? vecinas : mundo, pj.x, pj.y, vecinas.length ? null : evitar);
    }

    // --- globos ---
    function globo(x, y, texto, ms, favio) {
      var b = document.createElement("span");
      b.className = "office__bubble" + (favio ? " office__bubble--favio" : "");
      b.textContent = texto;
      b.style.left = Math.max(120, Math.min(W - 120, x)) + "px"; b.style.top = y + "px";
      stage.appendChild(b);
      requestAnimationFrame(function () { b.classList.add("is-on"); });
      setTimeout(function () { b.classList.remove("is-on"); setTimeout(function () { b.remove(); }, 250); }, ms);
    }
    function dice(quien, texto, ms) { globo(quien.x, quien.y - quien.p.fh - 6, texto, ms, quien === yo); }

    // conversaciones con Favio: [Favio, agente, Favio, agente]
    var CHARLA = {
      pm: [["¿Qué entra en esta versión?", "What goes into this release?"], ["Lo que resuelve el problema principal. El resto va a la lista.", "Whatever solves the main problem. The rest goes on the list."], ["Escríbelo: lo que no está escrito se discute dos veces.", "Write it down: what isn't written gets argued twice."], ["Ya está en el documento de alcance.", "It's already in the scope doc."]],
      designer: [["¿Cómo va el flujo de registro?", "How's the sign-up flow going?"], ["Le quité dos pantallas y se entiende sin explicarlo.", "I cut two screens and it makes sense without explaining."], ["Pruébalo con alguien que no lo haya visto.", "Test it with someone who hasn't seen it."], ["Mañana lo pruebo con usuarios.", "I'll test it with users tomorrow."]],
      "tech-lead": [["¿Esto aguanta si crece?", "Will this hold up if it grows?"], ["Sí, si no lo complicamos antes de tiempo.", "Yes, if we don't overbuild it too early."], ["Entonces, lo simple primero.", "Simple first, then."], ["Y medimos antes de optimizar.", "And we measure before we optimize."]],
      researcher: [["¿Qué salió de las entrevistas?", "What came out of the interviews?"], ["Que el problema no es el que creíamos.", "The problem isn't the one we thought."], ["Mejor saberlo antes de construir.", "Better to know before we build."], ["Te paso las notas.", "I'll send you my notes."]],
      analyst: [["¿Qué dicen los datos?", "What does the data say?"], ["La gente se cae en el segundo paso.", "People drop off at step two."], ["Ahí empezamos, entonces.", "That's where we start, then."], ["Te armo el embudo completo.", "I'll build you the full funnel."]],
      critico: [["Dime qué no te convence.", "Tell me what doesn't convince you."], ["Hay demasiadas opciones en la primera pantalla.", "Too many options on the first screen."], ["Tienes razón. Quitamos la mitad.", "You're right. We cut half."], ["Así sí me gusta.", "Now I like it."]],
      tutor: [["¿Algún consejo para la demo?", "Any advice for the demo?"], ["Muestra el problema antes que la solución.", "Show the problem before the solution."], ["Anotado.", "Noted."], ["Y deja tiempo para preguntas.", "And leave time for questions."]],
      secretaria: [["¿Tengo reuniones hoy?", "Do I have meetings today?"], ["Una con el equipo en la tarde.", "One with the team this afternoon."], ["Perfecto, llevo el avance.", "Great, I'll bring the progress."], ["Te dejo la sala reservada.", "I'll book the room for you."]],
      archivista: [["¿Dónde quedó la decisión del mes pasado?", "Where did last month's decision end up?"], ["Archivada, con el porqué.", "Filed, with the why."], ["Eso es lo que más sirve después.", "That's what helps the most later."], ["Por eso la guardo así.", "That's why I keep it that way."]]
    };
    // mensajes entre agentes: [de, para, mensaje, respuesta]
    var MSJ = [
      ["pm", "designer", ["¿Me pasas el prototipo?", "Can you send me the prototype?"], ["Va en camino.", "On its way."]],
      ["designer", "tech-lead", ["¿Se puede hacer así?", "Can we build it like this?"], ["Sí, con un ajuste.", "Yes, with one tweak."]],
      ["researcher", "analyst", ["Encontré un patrón en las entrevistas.", "Found a pattern in the interviews."], ["Lo cruzo con los datos.", "I'll check it against the data."]],
      ["analyst", "pm", ["El embudo mejoró.", "The funnel improved."], ["¡Bien! Sigamos por ahí.", "Nice! Let's keep going."]],
      ["critico", "designer", ["Ese botón no se ve.", "That button is hard to see."], ["Le subo el contraste.", "I'll raise the contrast."]],
      ["tech-lead", "pm", ["Listo para producción.", "Ready for production."], ["Avísame cuando salga.", "Ping me when it ships."]],
      ["secretaria", "pm", ["Te buscan en recepción.", "Someone's at the front desk for you."], ["Ya voy.", "Coming."]],
      ["archivista", "tech-lead", ["¿Documentaste el cambio?", "Did you document the change?"], ["Ya está en el repo.", "It's in the repo."]],
      ["tutor", "researcher", ["¿Cómo te fue en la entrevista?", "How did the interview go?"], ["Aprendí mucho.", "I learned a lot."]]
    ];

    var charlando = null, ocupados = {}, tanda = 0, intercambio = 0;
    function callar() { stage.querySelectorAll(".office__bubble").forEach(function (b) { b.remove(); }); }
    function libre_(ag) { ag.el.classList.remove("is-talk"); ocupados[ag.clave] = false; ir(ag, ag.casa, function () { mirarA(ag, ag.silla); }); }
    function conversar(ag) {
      var lineas = CHARLA[ag.clave] || [], mia = ++tanda;
      charlando = ag; ag.el.classList.add("is-talk");
      intercambio++; callar(); // máximo dos globos: lo que diga Favio y lo que le contesten
      mirarA(yo, ag); mirarA(ag, yo);
      var n = 0;
      (function siguiente() {
        if (charlando !== ag || mia !== tanda) return;
        if (n >= lineas.length) { charlando = null; libre_(ag); return; }
        var t = lineas[n][L], quien = n % 2 ? ag : yo;
        dice(quien, t, 2300);
        if (live) live.textContent = (quien === yo ? "Favio: " : ag.a.nom[L] + ": ") + t;
        n++;
        setTimeout(siguiente, 2500);
      })();
    }
    function terminarCharla() {
      if (!charlando) return;
      var ag = charlando; charlando = null; tanda++; libre_(ag);
    }

    // un agente va hasta el puesto de otro, le dice algo, el otro contesta y vuelve a su sitio
    function mensajeAlAzar() {
      if (charlando || enCurso) return; // un intercambio a la vez
      var libres = MSJ.filter(function (m) { return !ocupados[m[0]] && !ocupados[m[1]]; });
      if (!libres.length) return;
      var m = libres[Math.floor(Math.random() * libres.length)], a = porClave[m[0]], b = porClave[m[1]];
      if (!a || !b) return;
      ocupados[m[0]] = ocupados[m[1]] = true;
      var yoI = ++intercambio; enCurso = true;
      var c = junto(b, a);
      var ok = c && ir(a, c, function () {
        if (yoI !== intercambio) { enCurso = false; ocupados[m[1]] = false; libre_(a); return; }
        mirarA(a, b); mirarA(b, a);
        dice(a, m[2][L], 2100);
        setTimeout(function () { if (yoI === intercambio) dice(b, m[3][L], 2100); }, 2200);
        setTimeout(function () { enCurso = false; ocupados[m[1]] = false; mirarA(b, b.silla); libre_(a); }, 4500);
      });
      if (!ok) { enCurso = false; ocupados[m[0]] = ocupados[m[1]] = false; }
    }

    // --- Favio ---
    function irACasilla(c, alLlegar) { terminarCharla(); return ir(yo, c, alLlegar); }

    // --- sentarse: clic en una silla; Favio llega a la baldosa de al lado y se sienta ---
    function poseSentado(pj) {
      var si = pj.sentado;
      if (si.img && !si.el) { // la silla del mueble se cambia por el dibujo de Favio sentado en ella
        var t = stage.querySelectorAll(".office__tapa")[si.n];
        si.el = document.createElement("img");
        si.el.className = "office__sentado"; si.el.alt = ""; si.el.draggable = false;
        si.el.src = (EN ? "../" : "") + "assets/img/oficina/" + si.img + ".webp";
        si.el.style.cssText = "left:" + si.box[0] + "px;top:" + si.box[1] + "px;width:" + si.box[2] + "px;height:" + si.box[3] + "px;z-index:" + si.z;
        stage.appendChild(si.el);
        if (t) t.style.visibility = "hidden";
        pj.el.style.visibility = "hidden";
      }
      if (!si.img) pose(pj, si.espalda ? 3 : 2, si.pt[0], si.pt[1], false);
    }
    function levantarse(pj) {
      var si = pj.sentado; pj.sentado = null;
      if (si && si.el) {
        var t = stage.querySelectorAll(".office__tapa")[si.n];
        if (t) t.style.visibility = ""; si.el.remove(); si.el = null;
      }
      pj.el.style.visibility = ""; pj.el.style.clipPath = "";
    }
    function sillaEn(x, y) {
      var mejor = null, md = 1e9;
      (D.sillas || []).forEach(function (si) {
        var dx = Math.abs(x - si.pt[0]), dy = si.pt[1] - y;
        if (dx < 28 && dy > -14 && dy < 62 && dx + Math.abs(dy - 24) < md) { md = dx + Math.abs(dy - 24); mejor = si; }
      });
      return mejor;
    }
    function sentarse(si) {
      if (yo.sentado === si) return true;
      var c = si.cas, cand = mundo.filter(function (v) {
        return Math.abs(v[0] - c[0]) <= 1 && Math.abs(v[1] - c[1]) <= 1 && (v[0] !== c[0] || v[1] !== c[1]) && cruza(c, v) && !ocupada(v.join(","), yo);
      });
      var dest = cercana(cand, yo.x, yo.y);
      if (!dest) return false;
      return irACasilla(dest, function () { yo.sentado = si; });
    }
    function irA(ag) {
      if (charlando === ag) return;
      // el agente se queda donde está (termina el paso que lleva) y Favio va hasta él
      ocupados[ag.clave] = true; ag.ruta = ag.ruta.slice(0, 1); ag.alLlegar = null;
      var destino = ag.ruta.length ? ag.ruta[0] : ag.cas;
      var c = junto({ cas: destino, x: alEscenario(destino[0], destino[1]).x, y: alEscenario(destino[0], destino[1]).y }, yo);
      if (!c || !irACasilla(c, function () { conversar(ag); })) ocupados[ag.clave] = false;
    }

    var enCurso = false;

    // --- la mascota de Claude: va de puesto en puesto echando una mano ---
    var mascota = D.pj.claude ? caminante(crearPJ("claude", false), cercana(mundo, p0.x + 120, p0.y, usadas)) : null;
    if (mascota) { mascota.el.classList.replace("office__pj--favio", "office__pj--claude"); mascota.vel = 80; }
    function ayudar() {
      if (!mascota || mascota.ruta.length) return;
      var cand = agentes.filter(function (a) { return !ocupados[a.clave] && a !== charlando; });
      if (!cand.length) return;
      var a = cand[Math.floor(Math.random() * cand.length)], c = junto(a, mascota);
      if (c) ir(mascota, c, function () {
        mirarA(mascota, a); mascota.teclea = 2.6; // saca la laptop y le echa una mano
        var ch = document.createElement("span"); ch.className = "office__chispa"; ch.textContent = "✦";
        ch.style.left = mascota.x + "px"; ch.style.top = (mascota.y - mascota.p.fh - 4) + "px";
        stage.appendChild(ch); setTimeout(function () { ch.remove(); }, 1400);
      });
    }

    var VEL = 105;
    // paso de 4 tiempos: pierna adelante, de pie, la otra pierna, de pie (con un leve rebote)
    var CICLO_F = [4, 2, 5, 2], CICLO_E = [6, 3, 7, 3];
    function mover(pj, dt) {
      if (pj.sentado) {
        if (!pj.ruta.length) { poseSentado(pj); return; }
        levantarse(pj);
      }
      if (pj.ruta.length && !pj.sig) { // en su baldosa: antes de dar el paso, mira si la siguiente está libre
        var k = pj.ruta[0].join(",");
        if (ocupada(k, pj)) {
          pj.espera += dt;
          if (pj.espera > 0.45 && pj.meta) { // rodea; si no hay por dónde, se queda
            var r = camino(pj.cas, pj.meta, pj);
            if (r && r.length && !ocupada(r[0].join(","), pj)) { pj.ruta = r; pj.espera = 0; }
            else if (pj.espera > 2.5) { pj.ruta = []; var g = pj.alLlegar; pj.alLlegar = null; if (g) g(); }
          }
          pose(pj, pj.frente ? 2 : 3, pj.x, pj.y, pj.flip);
          return;
        }
        pj.sig = k; pj.espera = 0;
      }
      if (pj.ruta.length) {
        var c = pj.ruta[0], d = alEscenario(c[0], c[1]), dx = d.x - pj.x, dy = d.y - pj.y, dist = Math.hypot(dx, dy), sp = (pj.vel || VEL) * dt;
        if (dist <= sp) {
          pj.x = d.x; pj.y = d.y; pj.cas = c; pj.ruta.shift(); pj.sig = null;
          if (!pj.ruta.length && pj.alLlegar) { var f = pj.alLlegar; pj.alLlegar = null; f(); }
        } else { pj.x += dx / dist * sp; pj.y += dy / dist * sp; }
        if (Math.abs(dy) > 0.5) pj.frente = dy > 0;
        if (Math.abs(dx) > 0.5) pj.flip = pj.frente ? dx < 0 : dx > 0;
        pj.t += dt;
        var n = Math.floor(pj.t / 0.13) % 4, rebote = n % 2 ? (pj === mascota ? -2.5 : -1.5) : 0;
        pose(pj, (pj.frente ? CICLO_F : CICLO_E)[n], pj.x, pj.y + rebote, pj.flip);
      } else if (pj.teclea > 0) {
        pj.teclea -= dt; pj.t += dt;
        pose(pj, Math.floor(pj.t / 0.2) % 2, pj.x, pj.y, pj.flip);
      } else pose(pj, pj.frente ? 2 : 3, pj.x, pj.y, pj.flip);
      if (pj.conTag) { tag.style.left = pj.x + "px"; tag.style.top = (pj.y + 4) + "px"; }
    }
    function paso(dt) { mover(yo, dt); agentes.forEach(function (a) { mover(a, dt); }); if (mascota) mover(mascota, dt); }

    var playing = false, visible = false, raf = 0, last = 0, timerMsj = 0;
    function loop(now) {
      var dt = last ? Math.min(0.05, (now - last) / 1000) : 1 / 60;
      last = now; paso(dt); camara();
      if (visible) raf = requestAnimationFrame(loop); else { raf = 0; last = 0; }
    }
    function run() {
      if (!raf && visible) raf = requestAnimationFrame(loop);
      clearInterval(timerMsj);
      if (visible) timerMsj = setInterval(function () { if (!document.hidden) { mensajeAlAzar(); ayudar(); } }, 3200);
    }
    function play() { if (playing) return; playing = true; office.classList.add("is-playing"); }

    // en el teléfono la oficina se ve de cerca (alto completo) y la cámara sigue a Favio en horizontal
    var scale = 1, camX = 0;
    function fit() {
      var cw = office.clientWidth, ch = office.clientHeight;
      scale = cw < 640 ? ch / 680 : cw / W || 1;
      stage.style.setProperty("--s", scale);
      camara();
    }
    function camara() {
      var vis = office.clientWidth / scale, x = 0;
      if (vis < W) x = Math.max(0, Math.min(W - vis, yo.x - vis / 2));
      if (Math.abs(x - camX) > 0.5 || !x) { camX = x; stage.style.setProperty("--cx", (-camX * scale) + "px"); }
    }
    fit();
    if ("ResizeObserver" in window) new ResizeObserver(fit).observe(office); else window.addEventListener("resize", fit);
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; run(); }).observe(office);
    else { visible = true; run(); }

    if (start) start.addEventListener("click", function (e) { e.stopPropagation(); play(); office.focus({ preventScroll: true }); });
    stage.addEventListener("click", function (e) {
      if (e.target.closest(".office__pj")) return;
      play();
      var r = office.getBoundingClientRect(), ex = (e.clientX - r.left) / scale + camX, ey = (e.clientY - r.top) / scale;
      var si = sillaEn(ex, ey);
      if (si && sentarse(si)) return;
      var c = aCasilla(ex, ey);
      var s = alEscenario(c[0], c[1]), tomadas = {};
      agentes.forEach(function (a) { tomadas[a.cas.join(",")] = true; if (a.ruta.length) tomadas[a.ruta[a.ruta.length - 1].join(",")] = true; });
      if (!libre[c.join(",")] || tomadas[c.join(",")]) c = cercana(mundo, s.x, s.y, tomadas);
      if (c) irACasilla(c, null);
    });
  }

  function setupYear() { var y = $("#year"); if (y) y.textContent = new Date().getFullYear(); }

  setupTheme();
  setupLang();
  setupScroll();
  setupEntradas();
  setupTabs();
  setupOffice();
  setupYear();
})();
