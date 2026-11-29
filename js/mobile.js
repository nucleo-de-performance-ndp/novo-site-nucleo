/* Interações do celular (telas até 900px). As regras de layout ficam em /css/nucleo.css.
 *
 * No desktop, a home conta a história com cenas que travam a tela enquanto a rolagem conduz a
 * animação. No celular essas cenas eram desligadas e viravam listas paradas. Aqui elas voltam,
 * com o layout refeito para caber numa tela de celular:
 *   - cabeçalho: os links entram num menu (botão de duas barras);
 *   - Arkhen: a tela trava, a linha se desenha com a rolagem e aparece um passo de cada vez
 *     (a cena é do componente da página; o pos_build.py a liga no celular);
 *   - "O dia começa à meia-noite": a tela trava, o relógio anda e os cartões correm de lado,
 *     com o cartão da hora sempre na tela;
 *   - "Pergunte à Luna" (celular e desktop): a coluna da Luna trava e a rolagem passa pelas três
 *     perguntas, com a Luna "pensando" antes de cada resposta;
 *   - frentes de serviço: o baralho do desktop, com o cartão de baixo encolhendo ao ser coberto;
 *   - direção de arte: a galeria trava e desliza de lado com a rolagem;
 *   - resultados (celular e desktop): os números do placar contam ao entrar na tela.
 * Nas outras páginas (ligação em iniciar()): Arkhen e Como operamos ganham o baralho nos cartões
 * longos; A Núcleo, a linha do tempo que trava e desliza de lado.
 *
 * Entra pelo pos_build.py em todas as páginas do site e do blog. Com "reduzir movimento" ligado
 * no aparelho, nada trava: as galerias ficam de arrastar e as frentes abrem por toque.
 */
(function () {
  if (window.__ndMobile) return;
  window.__ndMobile = true;

  var mq = window.matchMedia ? window.matchMedia('(max-width: 900px)') : null;
  var reduz = false;
  try { reduz = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}
  var raiz = document.documentElement;
  var quadros = [];   // funções chamadas a cada rolagem (um requestAnimationFrame para todas)
  var raf = 0;

  function celular() { return !!(mq && mq.matches); }
  function limite(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function rodar() { raf = 0; for (var i = 0; i < quadros.length; i++) { try { quadros[i](); } catch (e) {} } }
  // roda de novo no quadro seguinte: as variáveis da cena (--p-dia, --ark-off) são escritas pelo
  // componente da página no mesmo quadro, e a última leitura não pode ficar um passo atrás
  function agendar() {
    if (raf) return;
    raf = requestAnimationFrame(function () { rodar(); raf = requestAnimationFrame(rodar); });
  }
  function variavel(nome) { return parseFloat(getComputedStyle(raiz).getPropertyValue(nome)) || 0; }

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

  /* ---------- Arkhen: um passo de cada vez, no ritmo da linha ---------- */
  function arkhen() {
    var sec = document.getElementById('nd-arkhen');
    var lis = sec ? sec.querySelectorAll('ol > li') : [];
    if (lis.length < 4) return false;
    if (sec.__nd) return true;
    sec.__nd = true;
    quadros.push(function () {
      var d = 1 - variavel('--ark-off');
      var passo = d >= 0.99 ? 3 : d >= 0.674 ? 2 : d >= 0.326 ? 1 : 0;
      var atuais = sec.querySelectorAll('ol > li');
      for (var i = 0; i < atuais.length; i++) atuais[i].classList.toggle('nd-cur', i === passo);
    });
    return true;
  }

  /* ---------- O dia: o cartão da hora fica sempre na tela ---------- */
  function dia() {
    var sec = document.getElementById('nd-dia');
    var ol = sec && sec.querySelector('ol[aria-label="O que acontece ao longo do dia"]');
    if (!ol || ol.children.length < 2) return false;
    if (ol.__nd) return true;
    ol.__nd = true;
    // o cartão da vez cresce com animação (css): ao terminar, a posição do carrossel é refeita
    ol.addEventListener('transitionend', agendar);
    quadros.push(function () {
      if (!celular()) { sec.style.removeProperty('--nd-dia-x'); return; }
      var li = ol.children, horas = [], i;
      for (i = 0; i < li.length; i++) {
        var m = /(\d{1,2}):(\d{2})/.exec(li[i].textContent || '');
        horas.push(m ? parseInt(m[1], 10) + parseInt(m[2], 10) / 60 : i);
      }
      var h = variavel('--p-dia') * 24, a = 0;
      for (i = 0; i < horas.length; i++) if (h >= horas[i]) a = i;
      var b = Math.min(a + 1, li.length - 1);
      var f = b > a ? limite((h - horas[a]) / Math.max(0.01, horas[b] - horas[a]), 0, 1) : 0;
      // o cartão da hora fica parado e inteiro na tela; a troca acontece no fim do intervalo
      f = f < 0.6 ? 0 : (f - 0.6) / 0.4;
      f = f * f * (3 - 2 * f);
      var x0 = li[0].offsetLeft;
      var x = (li[a].offsetLeft - x0) + f * (li[b].offsetLeft - li[a].offsetLeft);
      var max = Math.max(0, ol.scrollWidth - window.innerWidth);
      sec.style.setProperty('--nd-dia-x', (-limite(x, 0, max)).toFixed(1) + 'px');
    });
    return true;
  }

  /* ---------- Cena travada: quanto já se rolou desde que o elemento prendeu ---------- */
  // O elemento fica "sticky"; um espaçador logo depois dele dá o percurso da cena.
  function percurso(el, alturaDoPercurso) {
    var esp = document.createElement('div');
    esp.className = 'nd-percurso';
    esp.setAttribute('aria-hidden', 'true');
    el.parentNode.appendChild(esp);
    return {
      ajustar: function () { esp.style.height = Math.max(0, Math.round(alturaDoPercurso())) + 'px'; },
      rolado: function () {
        var topo = parseFloat(getComputedStyle(el).top) || 0;
        return topo + el.offsetHeight - esp.getBoundingClientRect().top;
      },
      total: function () { return esp.offsetHeight; }
    };
  }

  /* ---------- Galerias (direção de arte, resultados): deslizam de lado com a rolagem ---------- */
  function galeria(seletor) {
    return function () {
      var el = document.querySelector(seletor);
      if (!el || el.children.length < 2) return false;
      if (el.__nd) return true;
      el.__nd = true;
      if (reduz) return true;
      var p = percurso(el, function () { return celular() ? el.scrollWidth - el.clientWidth : 0; });
      function medir() {
        if (!celular()) { el.classList.remove('nd-trava'); el.style.removeProperty('top'); el.style.removeProperty('--nd-x'); p.ajustar(); return; }
        el.classList.add('nd-trava');
        el.style.setProperty('--nd-x', '0px');
        el.style.top = Math.max(12, Math.round((window.innerHeight - el.offsetHeight) / 2)) + 'px';
        p.ajustar();
      }
      medir();
      window.addEventListener('resize', medir);
      window.addEventListener('load', medir);
      setTimeout(medir, 1200);
      quadros.push(function () {
        if (!el.classList.contains('nd-trava')) return;
        el.style.setProperty('--nd-x', (-limite(p.rolado(), 0, p.total())).toFixed(1) + 'px');
      });
      return true;
    };
  }

  /* ---------- Frentes de serviço: o baralho ----------
   Como no desktop, cada frente é um cartão completo que trava no topo e o seguinte sobe por cima.
   No celular o cartão de baixo ainda encolhe e escurece conforme é coberto, deixando uma fresta de
   cada um aparecendo no topo, como um baralho. O quanto cada cartão está coberto vai na variável
   --nd-cobre (0 a 1); o css/nucleo.css faz o resto. */
  // achaCartas: função que devolve a lista de cartões (ou null enquanto a página não montou)
  function baralho(achaCartas, classe) {
    return function () {
      var cards = achaCartas();
      if (!cards || cards.length < 2) return false;
      var pai = cards[0].parentNode;
      if (pai.__nd) return true;
      pai.__nd = true;
      if (classe) {
        pai.classList.add('nd-baralho');
        for (var k = 0; k < cards.length; k++) { cards[k].classList.add('nd-carta'); cards[k].style.setProperty('--nd-i', k); }
      }
      if (reduz) return true;
      quadros.push(function () {
        var ativo = celular() && window.innerWidth <= 700;
        for (var i = 0; i < cards.length; i++) {
          var c = cards[i];
          if (!ativo || i === cards.length - 1) { c.style.removeProperty('--nd-cobre'); continue; }
          var topo = parseFloat(getComputedStyle(c).top) || 0;
          var prox = cards[i + 1].getBoundingClientRect().top;
          // 0 enquanto o próximo está a mais de meia tela; 1 quando ele já cobriu este
          var cobre = limite(1 - (prox - topo) / (window.innerHeight * 0.5), 0, 1);
          c.style.setProperty('--nd-cobre', cobre.toFixed(3));
        }
      });
      return true;
    };
  }
  var servicos = baralho(function () {
    var sec = document.getElementById('nd-servicos');
    return sec ? sec.querySelectorAll('article') : null;
  });

  /* Cartões de uma seção achada pelo título (h2). "seletor" escolhe os cartões dentro dela. */
  function cartasDaSecao(titulo, seletor) {
    return function () {
      var hs = document.querySelectorAll('h2');
      for (var i = 0; i < hs.length; i++) {
        if (hs[i].textContent.replace(/\s+/g, ' ').trim().indexOf(titulo) === 0) {
          var sec = hs[i].closest('section');
          return sec ? sec.querySelectorAll(seletor) : null;
        }
      }
      return null;
    };
  }
  /* Marca o contêiner dos cartões de uma seção como galeria (para a galeria() achar). */
  function marcaGaleria(titulo, seletor) {
    var acha = cartasDaSecao(titulo, seletor);
    return function () {
      var c = acha();
      if (!c || c.length < 2) return false;
      c[0].parentNode.classList.add('nd-galeria');
      return true;
    };
  }

  /* ---------- Pergunte à Luna: a cena trava e a rolagem passa pelas três perguntas ----------
   Vale no celular e no desktop. Cada trecho rolado escolhe a pergunta seguinte (o mesmo clique do
   botão, então o componente da página continua dono da resposta); a Luna "pensa" um instante e a
   resposta entra. A barra de três trechos mostra quanto falta. O toque numa pergunta segue valendo. */
  function luna() {
    var card = null, ps = document.querySelectorAll('p');
    for (var i = 0; i < ps.length; i++) if (ps[i].textContent.trim() === 'Pergunte à Luna') { card = ps[i].parentNode; break; }
    var botoes = card ? card.querySelectorAll('button') : [];
    var resp = card && card.querySelector('p[aria-live]');
    if (botoes.length < 2 || !resp) return false;
    if (card.__nd) return true;
    card.__nd = true;
    var col = card.parentNode, linha = col.parentNode;
    col.classList.add('nd-luna-col');
    card.classList.add('nd-luna-card');

    // indicador: um trecho por pergunta
    var barra = document.createElement('div');
    barra.className = 'nd-luna-barra';
    barra.setAttribute('aria-hidden', 'true');
    for (var k = 0; k < botoes.length; k++) barra.appendChild(document.createElement('span'));
    card.insertBefore(barra, card.firstChild.nextSibling);

    // "pensando": três pontos no lugar da resposta, por um instante
    var pontos = document.createElement('span');
    pontos.className = 'nd-luna-pontos';
    pontos.setAttribute('aria-hidden', 'true');
    pontos.innerHTML = '<i></i><i></i><i></i>';
    resp.insertBefore(pontos, resp.firstChild ? resp.firstChild.nextSibling : null);
    var tPensa = 0;
    function pensar() {
      if (reduz) return;
      clearTimeout(tPensa);
      resp.classList.remove('nd-luna-entra');
      resp.classList.add('nd-luna-pensa');
      tPensa = setTimeout(function () {
        resp.classList.remove('nd-luna-pensa');
        void resp.offsetWidth;
        resp.classList.add('nd-luna-entra');
      }, 650);
    }
    for (var b = 0; b < botoes.length; b++) botoes[b].addEventListener('click', function (e) { if (e.isTrusted) pensar(); });

    var atual = 0;
    function escolher(n) {
      if (n === atual) return;
      atual = n;
      var bs = card.querySelectorAll('button');
      if (bs[n]) bs[n].click();
      pensar();
    }
    if (reduz) return true;

    // O que trava: no desktop, a seção inteira (título e cartão juntos), se ela couber na tela;
    // no celular, só a coluna do cartão. O percurso é um espaçador logo depois do que trava, dentro
    // do mesmo bloco (um elemento preso não avança sobre o padding do bloco, então padding não serve).
    var alvo = col, natural = 0, percursoPx = 0;
    var espCol = document.createElement('div'), espSec = document.createElement('div');
    espCol.className = espSec.className = 'nd-luna-percurso';
    espCol.setAttribute('aria-hidden', 'true'); espSec.setAttribute('aria-hidden', 'true');
    linha.appendChild(espCol);
    linha.parentNode.insertBefore(espSec, linha.nextSibling);
    function medir() {
      espCol.style.height = espSec.style.height = '0px';
      col.classList.remove('nd-luna-trava'); linha.classList.remove('nd-luna-trava');
      col.style.top = linha.style.top = '';
      percursoPx = 0;
      if (celular()) col.classList.add('nd-luna-trava');   // no celular a lua sai antes de medir
      var cabeTudo = !celular() && linha.getBoundingClientRect().height <= window.innerHeight - 24;
      alvo = cabeTudo ? linha : col;
      var esp = cabeTudo ? espSec : espCol;
      var ar = alvo.getBoundingClientRect(), cr = alvo.parentNode.getBoundingClientRect();
      natural = ar.top - cr.top;
      if (ar.height > window.innerHeight - 24) { col.classList.remove('nd-luna-trava'); return; }
      percursoPx = Math.round(botoes.length * window.innerHeight * 0.5);
      alvo.classList.add('nd-luna-trava');
      alvo.style.top = Math.max(12, Math.round((window.innerHeight - ar.height) / 2)) + 'px';
      esp.style.height = percursoPx + 'px';
    }
    medir();
    window.addEventListener('resize', medir);
    window.addEventListener('load', medir);
    setTimeout(medir, 1200);

    var trechos = barra.children;
    quadros.push(function () {
      if (!percursoPx) return;
      // presa, a coluna fica parada enquanto a linha sobe: o deslocamento é o quanto já se rolou
      var desloc = alvo.getBoundingClientRect().top - (alvo.parentNode.getBoundingClientRect().top + natural);
      var p = limite(desloc / percursoPx, 0, 1);
      var n = Math.min(botoes.length - 1, Math.floor(p * botoes.length));
      for (var i = 0; i < trechos.length; i++) {
        var f = limite(p * trechos.length - i, 0, 1);
        trechos[i].style.setProperty('--f', f.toFixed(3));
      }
      escolher(n);
    });
    return true;
  }

  /* ---------- Resultados: os números do placar contam ao entrar na tela (celular e desktop) ---------- */
  function contagem() {
    var alvos = document.querySelectorAll('a.nd-open>span>span:first-child');
    if (!alvos.length) return false;
    if (window.__ndConta) return true;
    window.__ndConta = true;
    if (reduz || !('IntersectionObserver' in window)) return true;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        var el = e.target, final = el.__nd;
        var m = /^([+]?)(\d+)(?:,(\d+))?(.*)$/.exec(final);
        var casas = m[3] ? m[3].length : 0, alvo = parseFloat(m[2] + '.' + (m[3] || '0'));
        var t0 = null, DUR = 1100;
        (function passo(t) {
          if (t0 === null) t0 = t;
          var k = Math.min(1, (t - t0) / DUR), v = alvo * (1 - Math.pow(1 - k, 3));
          el.textContent = k < 1 ? m[1] + v.toFixed(casas).replace('.', ',') + m[4] : final;
          if (k < 1) requestAnimationFrame(passo);
        })(performance.now());
      });
    }, { threshold: 0.6 });
    for (var i = 0; i < alvos.length; i++) {
      var el = alvos[i], txt = el.textContent.trim();
      if (!/^[+]?\d+(?:,\d+)?\D*$/.test(txt)) continue;   // só números (as manchetes ficam como estão)
      el.__nd = txt;
      io.observe(el);
    }
    return true;
  }

  /* As páginas do canvas são montadas pelo React depois do carregamento: tenta até existir. */
  function iniciar() {
    raiz.classList.add('nd-m');
    if (!reduz) raiz.classList.add('nd-cenas');
    var rota = location.pathname.replace(/\.html$/, '').replace(/\/index$/, '/') || '/';
    var porPagina = {
      '/': [arkhen, luna, dia, servicos, galeria('.nd-cgrid'), contagem],
      // Arkhen: os agentes de cada vertical viram o baralho
      '/arkhen': [baralho(cartasDaSecao('Agentes em cada vertical', 'a.nx-card'), true)],
      // Como operamos: os quatro primeiros passos viram o baralho
      '/como-operamos': [baralho(cartasDaSecao('Como começa', 'ol > li'), true)],
      // A Núcleo: a linha do tempo (2021, 2023, 2025) trava e desliza de lado
      '/a-nucleo': [marcaGaleria('Três movimentos', 'ol > li'), galeria('.nd-galeria')]
    };
    var passos = [menu].concat(porPagina[rota] || []);
    var n = 0, t = setInterval(function () {
      passos = passos.filter(function (f) { try { return !f(); } catch (e) { return false; } });
      agendar();
      if (!passos.length || ++n > 60) clearInterval(t);
    }, 150);
    window.addEventListener('scroll', agendar, { passive: true });
    window.addEventListener('resize', agendar);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
