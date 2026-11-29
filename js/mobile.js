/* Interações do celular (telas até 900px). As regras de layout ficam em /css/nucleo.css.
 *
 * No desktop, a home conta a história com cenas presas à rolagem; no celular essas cenas viravam
 * listas compridas, uma embaixo da outra. Aqui cada uma ganha um gesto próprio do celular:
 *   - cabeçalho: os links entram num menu (botão de duas barras);
 *   - "O dia começa à meia-noite": os cartões viram um carrossel de arrastar e o relógio acompanha;
 *   - Arkhen: a linha se desenha quando o diagrama entra na tela;
 *   - frentes de serviço: sanfona (toque para abrir), no lugar dos cartões empilhados.
 * Os carrosséis de direção de arte e de resultados são só CSS.
 *
 * Entra pelo pos_build.py em todas as páginas do site e do blog. Tudo aqui é acréscimo: se o script
 * não rodar, a página continua como era (a classe nd-m, que liga as regras de CSS, não é posta).
 */
(function () {
  if (window.__ndMobile) return;
  window.__ndMobile = true;

  var mq = window.matchMedia ? window.matchMedia('(max-width: 900px)') : null;
  var reduz = false;
  try { reduz = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  function celular() { return !!(mq && mq.matches); }

  /* ---------- Cabeçalho: menu ---------- */
  function menu() {
    var h = document.querySelector('header');
    var nav = h && h.querySelector('nav[aria-label="Principal"]');
    if (!nav || h.querySelector('.nd-burger')) return !!nav;
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'nd-burger';
    b.setAttribute('aria-label', 'Abrir menu');
    b.setAttribute('aria-expanded', 'false');
    b.innerHTML = '<span aria-hidden="true"></span><span aria-hidden="true"></span>';
    function abrir(on) {
      h.classList.toggle('nd-menu-on', on);
      b.setAttribute('aria-expanded', on ? 'true' : 'false');
      b.setAttribute('aria-label', on ? 'Fechar menu' : 'Abrir menu');
    }
    b.addEventListener('click', function () { abrir(!h.classList.contains('nd-menu-on')); });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) abrir(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') abrir(false); });
    h.classList.add('nd-head');
    h.appendChild(b);
    return true;
  }

  /* ---------- O dia: carrossel e relógio ---------- */
  function dia() {
    var sec = document.getElementById('nd-dia');
    var ol = sec && sec.querySelector('ol[aria-label="O que acontece ao longo do dia"]');
    if (!ol || !ol.children.length) return false;
    if (ol.__nd) return true;
    ol.__nd = true;
    var relogio = null, spans = sec.querySelectorAll('span');
    for (var i = 0; i < spans.length; i++) {
      if (!spans[i].children.length && spans[i].textContent.trim() === '24h') { relogio = spans[i]; break; }
    }
    var raf = 0;
    function ler() {
      raf = 0;
      if (!celular()) {
        sec.style.removeProperty('--p-dia'); sec.style.removeProperty('--dia-off');
        if (relogio && relogio.__nd) { relogio.textContent = '24h'; relogio.__nd = false; }
        return;
      }
      // cartão mais perto da margem esquerda do carrossel
      var base = ol.getBoundingClientRect().left, melhor = null, dist = 1e9;
      for (var k = 0; k < ol.children.length; k++) {
        var d = Math.abs(ol.children[k].getBoundingClientRect().left - base - 16);
        if (d < dist) { dist = d; melhor = ol.children[k]; }
      }
      var m = melhor && /(\d{1,2}):(\d{2})/.exec(melhor.textContent || '');
      if (!m) return;
      var fim = ol.scrollLeft >= ol.scrollWidth - ol.clientWidth - 4;
      var p = fim ? 1 : (parseInt(m[1], 10) + parseInt(m[2], 10) / 60) / 24;
      sec.style.setProperty('--p-dia', p.toFixed(4));
      sec.style.setProperty('--dia-off', (1 - p).toFixed(4));
      if (relogio) { relogio.textContent = m[1] + ':' + m[2]; relogio.__nd = true; }
    }
    function agendar() { if (!raf) raf = requestAnimationFrame(ler); }
    ol.addEventListener('scroll', agendar, { passive: true });
    window.addEventListener('resize', agendar);
    ler();
    return true;
  }

  /* ---------- Arkhen: a linha se desenha ao entrar na tela ---------- */
  function arkhen() {
    var sec = document.getElementById('nd-arkhen');
    var svg = sec && sec.querySelector('svg[viewBox="0 -8 84 98"]');
    if (!svg) return false;
    if (sec.__nd) return true;
    sec.__nd = true;
    if (!celular() || reduz || !('IntersectionObserver' in window)) return true;
    sec.style.setProperty('--ark-off', '1');
    sec.style.setProperty('--tick-off', '1');
    var feito = false;
    function desenhar() {
      if (feito) return;
      feito = true;
      var t0 = null, DUR = 1700;
      (function passo(t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / DUR);
        var e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        sec.style.setProperty('--ark-off', (1 - e).toFixed(4));
        if (k < 1) requestAnimationFrame(passo);
        else { sec.style.removeProperty('--ark-off'); sec.style.removeProperty('--tick-off'); }
      })(performance.now());
    }
    var io = new IntersectionObserver(function (es) {
      for (var i = 0; i < es.length; i++) if (es[i].isIntersecting) { io.disconnect(); desenhar(); }
    }, { threshold: 0.35 });
    io.observe(svg);
    // rede de segurança: a linha nunca fica escondida para sempre
    setTimeout(function () { if (!feito && !document.hidden) { var r = svg.getBoundingClientRect(); if (r.top < window.innerHeight && r.bottom > 0) desenhar(); } }, 4000);
    return true;
  }

  /* ---------- Frentes de serviço: sanfona ---------- */
  function servicos() {
    var sec = document.getElementById('nd-servicos');
    var cards = sec ? sec.querySelectorAll('article') : [];
    if (!cards.length) return false;
    if (sec.__nd) return true;
    sec.__nd = true;
    function abrir(alvo) {
      for (var i = 0; i < cards.length; i++) {
        var on = cards[i] === alvo && !cards[i].classList.contains('nd-on');
        cards[i].classList.toggle('nd-on', on);
        cards[i].setAttribute('aria-expanded', on ? 'true' : 'false');
      }
    }
    for (var i = 0; i < cards.length; i++) (function (c) {
      c.setAttribute('aria-expanded', 'false');
      c.addEventListener('click', function (e) {
        if (!celular() || (e.target.closest && e.target.closest('a'))) return;
        abrir(c);
      });
      c.addEventListener('keydown', function (e) {
        if (!celular() || e.target !== c || (e.key !== 'Enter' && e.key !== ' ')) return;
        e.preventDefault(); abrir(c);
      });
      c.tabIndex = 0;
    })(cards[i]);
    abrir(cards[0]);
    return true;
  }

  /* As páginas do canvas são montadas pelo React depois do carregamento: tenta até existir. */
  function iniciar() {
    document.documentElement.classList.add('nd-m');
    var home = location.pathname === '/' || /\/index\.html$/.test(location.pathname);
    var passos = home ? [menu, dia, arkhen, servicos] : [menu];
    var n = 0, t = setInterval(function () {
      passos = passos.filter(function (f) { try { return !f(); } catch (e) { return false; } });
      if (!passos.length || ++n > 60) clearInterval(t);
    }, 150);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
