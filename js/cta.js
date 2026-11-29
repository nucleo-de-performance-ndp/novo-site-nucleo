/* Botão fixo de contato ("Pedir proposta"), no canto inferior direito, junto do WhatsApp.
 *
 * Entra em todas as páginas do site e do blog pelo pos_build.py (fica fora do /contato e das landings).
 * O WhatsApp continua sempre visível; o "Pedir proposta" aparece depois que o botão da abertura sai
 * da tela e some enquanto algum outro botão "Fale com a Núcleo" estiver visível, para não repetir.
 * O link do WhatsApp é lido do botão flutuante da própria página (o número fica num lugar só).
 */
(function () {
  if (window.__ndDock) return;
  window.__ndDock = true;

  var SELETOR_BOTOES = 'a[href="/contato"]';
  var dock, cta, raf = 0;

  function botoesDaPagina() {
    var lista = document.querySelectorAll(SELETOR_BOTOES), out = [];
    for (var i = 0; i < lista.length; i++) {
      var a = lista[i];
      if (dock && dock.contains(a)) continue;
      if (a.closest('footer')) continue;
      if (/Fale com a Núcleo/.test(a.textContent || '')) out.push(a);
    }
    return out;
  }

  function algumVisivel(lista) {
    var h = window.innerHeight;
    for (var i = 0; i < lista.length; i++) {
      var r = lista[i].getBoundingClientRect();
      if (r.width && r.bottom > 0 && r.top < h) return true;
    }
    return false;
  }

  function atualizar() {
    raf = 0;
    if (!cta) return;
    var mostrar = window.scrollY > window.innerHeight * 0.6 && !algumVisivel(botoesDaPagina());
    cta.classList.toggle('nd-dock-on', mostrar);
    cta.tabIndex = mostrar ? 0 : -1;
    cta.setAttribute('aria-hidden', mostrar ? 'false' : 'true');
  }

  function agendar() {
    if (!raf) raf = requestAnimationFrame(atualizar);
  }

  function montar() {
    if (dock) return;
    dock = document.createElement('div');
    dock.className = 'nd-dock';

    cta = document.createElement('a');
    cta.className = 'nd-dock-cta';
    cta.href = '/contato';
    cta.innerHTML = 'Pedir proposta <span aria-hidden="true">→</span>';
    cta.addEventListener('click', function () {
      try { if (window.gtag) window.gtag('event', 'clique_cta_fixo', { link_text: 'Pedir proposta' }); } catch (e) {}
    });
    dock.appendChild(cta);

    // O flutuante do WhatsApp da página passa a morar no dock (o original fica escondido pelo CSS).
    var wa = document.querySelector('a[href*="wa.me"][style*="position: fixed"]');
    if (wa) {
      var w = document.createElement('a');
      w.className = 'nd-dock-wa';
      w.href = wa.getAttribute('href');
      w.target = '_blank';
      w.rel = 'noopener';
      w.setAttribute('aria-label', wa.getAttribute('aria-label') || 'Falar com a Núcleo pelo WhatsApp');
      w.title = wa.getAttribute('title') || 'Falar pelo WhatsApp';
      w.innerHTML = wa.innerHTML;
      dock.appendChild(w);
    }

    document.body.appendChild(dock);
    document.documentElement.classList.add('nd-com-dock');
    atualizar();
  }

  window.addEventListener('scroll', agendar, { passive: true });
  window.addEventListener('resize', agendar);

  // As páginas do canvas são montadas pelo React depois do carregamento: espera o conteúdo existir.
  function quandoPronto() {
    if (document.querySelector('footer')) { montar(); return; }
    var tentativas = 0, t = setInterval(function () {
      if (document.querySelector('footer') || ++tentativas > 40) { clearInterval(t); montar(); }
    }, 150);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', quandoPronto);
  else quandoPronto();
})();
