/* Medição da Núcleo: GA4 via gtag.js
 * Conta "SomosNucleo" (417652816) › propriedade "Somosnucleo" (566143578)
 * › fluxo da Web "Site Núcleo (somosnucleo.ai + LPs)", ID de métricas G-HD05J29BCT.
 *
 * Como funciona:
 * - Carrega o gtag.js numa camada própria (window.gaLayer). Assim, o window.dataLayer continua
 *   sendo só o barramento de eventos das páginas.
 * - Repassa ao GA4 todo evento que uma página empurra no dataLayer, por exemplo:
 *     dataLayer.push({ event: 'lead_vsl_geo', faixa_faturamento: 'ate100', qualificado: true })
 *   Só seguem os parâmetros da lista PARAMS. Texto livre e dados pessoais ficam de fora,
 *   porque o GA proíbe PII. Parâmetro novo precisa entrar na lista e virar dimensão
 *   personalizada no GA4.
 * - Registra cliques em links de WhatsApp, e-mail e telefone em qualquer página.
 * - Visualização de página (inclusive a navegação do blog por pushState), rolagem, cliques
 *   de saída, busca no blog (?q=) e formulários vêm da métrica otimizada do próprio GA4.
 * - Os testes locais também chegam ao GA, com o nome do host "localhost": filtre por ele nos relatórios.
 * - Os domínios cruzados (somosnucleo.ai e nucleo-lps-geo.vercel.app) ficam nas configurações
 *   da tag do Google no GA4 (contêiner GTM-N4TH3QH4), não aqui.
 *
 * O mesmo arquivo existe em js/medicao.js (site) e em landing-pages/js/medicao.js (LPs), que
 * são dois deploys. Mantenha as duas cópias iguais.
 * Se o site passar a usar um contêiner do Google Tag Manager com a tag do GA4, retire este
 * arquivo para não contar tudo em dobro. Os eventos do dataLayer continuam servindo ao GTM.
 */
(function () {
  'use strict';
  if (window.__nucleoMedicao) return;
  window.__nucleoMedicao = true;

  var ID = 'G-HD05J29BCT';
  var CAMADA = 'gaLayer';
  var PARAMS = ['faixa_faturamento', 'faixa_investimento', 'qualificado', 'tem_pergunta'];

  var camada = window[CAMADA] = window[CAMADA] || [];
  function gtag() { camada.push(arguments); }
  gtag('js', new Date());
  gtag('config', ID);

  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID + '&l=' + CAMADA;
  (document.head || document.documentElement).appendChild(s);

  function valor(v) {
    if (typeof v === 'boolean') return v ? 'sim' : 'não';
    if (typeof v === 'number' && isFinite(v)) return String(v);
    if (typeof v === 'string' && v) return v.slice(0, 100);
    return undefined;
  }

  /* dataLayer → GA4 */
  function repassar(msg) {
    if (!msg || typeof msg !== 'object' || typeof msg.event !== 'string') return;
    // Nome válido no GA4 (letra inicial, até 40 caracteres). Exclui os eventos internos gtm.*.
    if (!/^[A-Za-z][A-Za-z0-9_]{0,39}$/.test(msg.event)) return;
    var p = {};
    for (var i = 0; i < PARAMS.length; i++) {
      var v = valor(msg[PARAMS[i]]);
      if (v !== undefined) p[PARAMS[i]] = v;
    }
    // A LP de captura manda o texto da pergunta à IA: vai só se houve pergunta, nunca o texto.
    if (p.tem_pergunta === undefined && typeof msg.pergunta_ia === 'string') {
      p.tem_pergunta = valor(!!msg.pergunta_ia.trim());
    }
    gtag('event', msg.event, p);
  }

  var dl = window.dataLayer = window.dataLayer || [];
  var anteriores = dl.slice();
  var pushOriginal = dl.push;
  dl.push = function () {
    var r = pushOriginal.apply(dl, arguments);
    for (var i = 0; i < arguments.length; i++) {
      try { repassar(arguments[i]); } catch (e) {}
    }
    return r;
  };
  for (var j = 0; j < anteriores.length; j++) {
    try { repassar(anteriores[j]); } catch (e) {}
  }

  /* Cliques de contato direto */
  var CONTATOS = [
    [/^https?:\/\/(wa\.me|api\.whatsapp\.com|web\.whatsapp\.com)\//i, 'clique_whatsapp'],
    [/^mailto:/i, 'clique_email'],
    [/^tel:/i, 'clique_telefone']
  ];
  document.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var href = a.getAttribute('href') || '';
    for (var i = 0; i < CONTATOS.length; i++) {
      if (CONTATOS[i][0].test(href)) {
        // Botão só com ícone (ex.: o flutuante do WhatsApp): usa o aria-label ou o title.
        var texto = (a.textContent || '').replace(/\s+/g, ' ').trim() || a.getAttribute('aria-label') || a.getAttribute('title') || '';
        gtag('event', CONTATOS[i][1], texto ? { link_text: texto.slice(0, 100) } : {});
        return;
      }
    }
  }, true);
})();
