/* Medição da Núcleo: GA4, Google Ads e pixel da Meta
 * GA4: conta "SomosNucleo" (417652816) › propriedade "Somosnucleo" (566143578)
 * › fluxo da Web "Site Núcleo (somosnucleo.ai + LPs)", ID de métricas G-HD05J29BCT.
 * Google Ads: AW-16749977565 (conta 668-844-5123). Todo lead (lead_contato_site, lead_direto_geo,
 * lead_vsl_geo, lead_auditoria_geo) conta em "Lead - Site Núcleo", ação principal que entra nos lances.
 * O clique no WhatsApp conta em "WhatsApp - Site Núcleo", ação secundária que serve só para observação.
 * As duas ações são exclusivas do site novo. As do site antigo continuam como estavam.
 * Meta: pixel 1523731624974717, com PageView em toda página, Lead nos leads e Contact no WhatsApp.
 * Solabs: pixel de rastreamento, site do somosnucleo.ai (website-id b4f82668-…).
 * As tags de mídia e a Solabs só disparam em somosnucleo.ai e nucleo-lps-geo.vercel.app (ou com ?midia_teste).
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
 * - Guarda na sessão as UTMs e os IDs de clique da chegada, a página de entrada e de onde a visita
 *   veio, que o js/leads.js manda junto com o lead.
 * - Todo evento de lead ganha um lead_id, o mesmo no GA4, no Google Ads (transaction_id), na Meta
 *   (eventID) e no lead que o js/leads.js entrega ao n8n. O envio que falha vira o evento
 *   envio_lead_falhou.
 * - Visualização de página (inclusive a navegação do blog por pushState), rolagem, cliques
 *   de saída, busca no blog (?q=) e formulários vêm da métrica otimizada do próprio GA4.
 * - Os testes locais também chegam ao GA, com o nome do host "localhost": filtre por ele nos relatórios.
 * - Os domínios cruzados (somosnucleo.ai e nucleo-lps-geo.vercel.app) ficam nas configurações
 *   da tag do Google no GA4 (contêiner GTM-N4TH3QH4), não aqui.
 *
 * As LPs (/auditoria-seo, /captura e /vsl) são servidas pelo próprio site e usam este arquivo.
 * A cópia em landing-pages/js/medicao.js só serve ao deploy antigo das LPs
 * (nucleo-lps-geo.vercel.app). Mantenha as duas iguais enquanto esse deploy existir.
 * Se o site passar a usar um contêiner do Google Tag Manager com essas tags (GA4, Google Ads ou
 * Meta), tire daqui o que for para o GTM, para não contar em dobro. Os eventos do dataLayer
 * continuam servindo ao GTM.
 */
(function () {
  'use strict';
  if (window.__nucleoMedicao) return;
  window.__nucleoMedicao = true;

  var ID = 'G-HD05J29BCT';
  var CAMADA = 'gaLayer';
  var PARAMS = ['faixa_faturamento', 'faixa_investimento', 'qualificado', 'tem_pergunta'];

  /* Mídia: só o necessário. */
  var ADS = 'AW-16749977565';
  var ADS_LEAD = ADS + '/Jbg0CP_Pt8EdEN2_gbM-';      // "Lead - Site Núcleo" (principal)
  var ADS_WHATSAPP = ADS + '/mRDUCILQt8EdEN2_gbM-';  // "WhatsApp - Site Núcleo" (secundária)
  var META_PIXEL = '1523731624974717';
  var LEADS = { lead_contato_site: 1, lead_direto_geo: 1, lead_vsl_geo: 1, lead_auditoria_geo: 1 };
  // As tags de mídia só disparam nos domínios de produção, para teste não entrar no sinal das
  // campanhas. Em outro host, o que seria enviado aparece no console. ?midia_teste força o envio.
  // Lead de teste (?lead_teste, ver js/leads.js) não vira negócio no CRM, então também não conta na mídia.
  var MIDIA = (/(^|\.)somosnucleo\.ai$|^nucleo-lps-geo\.vercel\.app$/.test(location.hostname) &&
    !/[?&]lead_teste\b/.test(location.search)) || /[?&]midia_teste\b/.test(location.search);

  // Campanha da chegada (UTMs e IDs de clique), guardada na sessão para o js/leads.js mandar junto
  // com o lead ao CRM, mesmo que a pessoa navegue antes de preencher. Uma chegada nova com
  // parâmetros substitui o conjunto inteiro. Junto ficam a página de entrada e de onde a visita
  // veio (sem a query), que dão o canal ao lead que chega sem UTM: busca orgânica, IA, indicação.
  try {
    var q = new URLSearchParams(location.search);
    var CAMPANHA = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid', 'fbclid', 'msclkid'];
    var chegadaNova = CAMPANHA.some(function (k) { return q.get(k); });
    if (chegadaNova) {
      CAMPANHA.forEach(function (k) {
        var v = q.get(k);
        if (v) sessionStorage.setItem('nucleo_' + k, v.slice(0, 300)); else sessionStorage.removeItem('nucleo_' + k);
      });
    }
    if (chegadaNova || !sessionStorage.getItem('nucleo_entrada')) {
      sessionStorage.setItem('nucleo_entrada', location.pathname.slice(0, 200));
      var veioDe = '';
      try {
        var ref = new URL(document.referrer);
        if (ref.hostname !== location.hostname) veioDe = (ref.origin + ref.pathname).slice(0, 300);
      } catch (e2) {}
      if (veioDe) sessionStorage.setItem('nucleo_referrer', veioDe); else sessionStorage.removeItem('nucleo_referrer');
    }
  } catch (e) {}

  var camada = window[CAMADA] = window[CAMADA] || [];
  function gtag() { camada.push(arguments); }
  gtag('js', new Date());
  gtag('config', ID);
  // A tag do Google do Ads (GT-MBLKMNFV) está combinada com três propriedades GA4 que não são deste
  // site; ao carregar o Ads, elas receberiam as visitas também. Aqui os dados vão só para o G-HD05J29BCT.
  ['G-278GVMZVET', 'G-FCM8G8LHN7', 'G-SQ8824503M'].forEach(function (id) { window['ga-disable-' + id] = true; });
  if (MIDIA) gtag('config', ADS);

  function carregar(src) {
    var el = document.createElement('script');
    el.async = true;
    el.src = src;
    (document.head || document.documentElement).appendChild(el);
  }
  carregar('https://www.googletagmanager.com/gtag/js?id=' + ID + '&l=' + CAMADA);

  // Pixel da Meta (código base oficial). O PageView das navegações do blog (pushState) é automático.
  if (MIDIA && !window.fbq) {
    var fbq = window.fbq = function () {
      if (fbq.callMethod) fbq.callMethod.apply(fbq, arguments); else fbq.queue.push(arguments);
    };
    if (!window._fbq) window._fbq = fbq;
    fbq.push = fbq; fbq.loaded = true; fbq.version = '2.0'; fbq.queue = [];
    carregar('https://connect.facebook.net/en_US/fbevents.js');
    fbq('init', META_PIXEL);
    fbq('track', 'PageView');
  }

  // Solabs (rastreamento da Núcleo, base Umami): mede a navegação e acrescenta um código às mensagens
  // de WhatsApp para ligar a conversa à visita. Site próprio do somosnucleo.ai na Solabs (o do
  // nucleodeperformance.com.br recusa outro domínio). Só nos domínios de produção, como a mídia.
  if (MIDIA && !document.querySelector('script[src*="solabs.com.br"]')) {
    var solabs = document.createElement('script');
    solabs.defer = true;
    solabs.src = 'https://app.solabs.com.br/public/api/solabs/tracking/pixel.js';
    solabs.setAttribute('data-website-id', 'b4f82668-af69-493e-862c-a5580f437e25');
    solabs.setAttribute('data-whatsapp-text', 'Olá! Quero entender como a Núcleo pode ajudar minha empresa a crescer com marketing, performance e IA.');
    (document.head || document.documentElement).appendChild(solabs);
  }

  // `id` é o lead_id: vai como transaction_id ao Google Ads e como eventID à Meta. Evita contar o
  // mesmo lead duas vezes e é a chave para o n8n devolver conversões do CRM sem duplicar.
  function conversao(adsSendTo, metaEvento, metaParams, id) {
    if (!MIDIA) {
      if (window.console) console.info('[medição] não enviado (host de teste):', adsSendTo, metaEvento, metaParams || {}, id || '');
      return;
    }
    gtag('event', 'conversion', id ? { send_to: adsSendTo, transaction_id: id } : { send_to: adsSendTo });
    if (id) window.fbq('track', metaEvento, metaParams || {}, { eventID: id });
    else window.fbq('track', metaEvento, metaParams || {});
  }

  function novoId() {
    try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) {}
    return 'l' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
  }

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
    // O id do lead mora no próprio evento do dataLayer: o js/leads.js lê daqui (ou cria, se chegar
    // antes) e manda o mesmo id ao n8n. No GA4 ele vai como parâmetro do evento, sem virar dimensão.
    if (LEADS[msg.event]) {
      if (!msg.lead_id) msg.lead_id = novoId();
      p.lead_id = String(msg.lead_id).slice(0, 100);
    }
    gtag('event', msg.event, p);
    if (LEADS[msg.event]) conversao(ADS_LEAD, 'Lead', { content_name: msg.event }, p.lead_id);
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
        if (CONTATOS[i][1] === 'clique_whatsapp') conversao(ADS_WHATSAPP, 'Contact');
        return;
      }
    }
  }, true);
})();
