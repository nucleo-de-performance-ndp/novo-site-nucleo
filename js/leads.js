/* Leads da Núcleo: entrega os dados dos formulários ao n8n (fluxo "Formulários_NDP — site novo",
 * webhook /webhook/site-nucleo), que grava na aba "somosnucleo.ai" da planilha "[NDP] leads", cria o
 * negócio no RD CRM e anota nele tudo o que o formulário perguntou e de onde a visita veio.
 *
 * Uso nas páginas, depois de validar o formulário e de empurrar o evento no dataLayer:
 *   window.nucleoLead && window.nucleoLead({ origem: 'lead_contato_site', nome: ..., email: ..., telefone: ..., ... })
 * - `origem` é o mesmo nome do evento do dataLayer (o que o GA4, o Google Ads e a Meta contam).
 *   Origem que começa com "lead_" cria um negócio. Qualquer outra é um complemento do último lead
 *   da página (pedido de conversa, auditoria gerada...): basta mandar a origem e os campos novos,
 *   e o n8n anota no negócio que já existe.
 * - Todo lead leva um `lead_id`, o mesmo que o js/medicao.js manda ao GA4 (parâmetro lead_id), ao
 *   Google Ads (transaction_id) e à Meta (eventID). É por ele que se cruza o CRM com a mídia.
 * - Vão junto: UTMs e IDs de clique da chegada, página de entrada e de onde a visita veio (guardados
 *   na sessão pelo js/medicao.js) e os identificadores de navegador do GA4, da Meta e do Google Ads
 *   (_ga, _fbp, _fbc, _gcl_aw), que servem para devolver conversões do CRM às plataformas.
 *
 * Só envia nos domínios de produção (somosnucleo.ai e nucleo-lps-geo.vercel.app). Em outro host, o que
 * seria enviado aparece no console. Com ?lead_teste na URL (em qualquer host) o lead é enviado marcado
 * como teste: o n8n grava na planilha e não cria negócio no CRM, e a mídia não conta a conversão.
 * Com ?lead_teste=crm ele segue o caminho inteiro, com negócio no CRM.
 *
 * O mesmo arquivo existe em landing-pages/js/leads.js, para o deploy antigo das LPs. Mantenha os dois iguais.
 */
(function () {
  'use strict';
  if (window.nucleoLead) return;

  var WEBHOOK = 'https://hookauto.nucleodeperformance.com.br/webhook/site-nucleo';
  var CAMPANHA = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'gbraid', 'wbraid', 'fbclid', 'msclkid'];
  var EXTRAS = ['cargo', 'site', 'mensagem', 'faixa_faturamento', 'qualificado', 'pergunta_ia', 'dominio', 'marca', 'palavras_chave', 'contexto', 'auditoria_url'];
  var LONGOS = { mensagem: 2000, contexto: 2000, auditoria_url: 500 };
  var HOST_PRODUCAO = /(^|\.)somosnucleo\.ai$|^nucleo-lps-geo\.vercel\.app$/.test(location.hostname);
  var TESTE = /[?&]lead_teste\b/.test(location.search);
  var TESTE_CRM = /[?&]lead_teste=crm\b/.test(location.search);
  var ultimo = null; // o último lead enviado nesta página, para os complementos

  // Texto simples: sem marcação, que poderia virar código na planilha, no CRM ou nos avisos.
  function texto(v, max) {
    if (typeof v === 'boolean') return v ? 'sim' : 'não';
    return String(v == null ? '' : v).replace(/[<>{}\[\]\\`]/g, '').replace(/\s+/g, ' ').trim().slice(0, max || 200);
  }
  // Mesmo formato que o site antigo mandava: (11) 98765-4321.
  function telefone(v) {
    var d = String(v || '').replace(/\D/g, '');
    if (d.length > 11 && d.slice(0, 2) === '55') d = d.slice(2);
    d = d.slice(0, 11);
    return d.length <= 10 ? d.replace(/^(\d{2})(\d{4})(\d{0,4})$/, '($1) $2-$3') : d.replace(/^(\d{2})(\d{5})(\d{0,4})$/, '($1) $2-$3');
  }
  function sessao(k) {
    try { return sessionStorage.getItem('nucleo_' + k) || ''; } catch (e) { return ''; }
  }
  function campanha(k) {
    var url = '';
    try { url = new URLSearchParams(location.search).get(k) || ''; } catch (e) {}
    return url ? url.slice(0, 300) : sessao(k);
  }
  function cookie(nome) {
    try {
      var m = document.cookie.match(new RegExp('(?:^|; )' + nome + '=([^;]*)'));
      return m ? decodeURIComponent(m[1]).slice(0, 300) : '';
    } catch (e) { return ''; }
  }
  function novoId() {
    try { if (window.crypto && crypto.randomUUID) return crypto.randomUUID(); } catch (e) {}
    return 'l' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
  }
  // O id do lead mora no evento do dataLayer: quem chegar primeiro (este arquivo ou o js/medicao.js)
  // cria, e o outro reaproveita. Assim o CRM e a mídia falam do mesmo lead.
  function idDoEvento(origem) {
    var dl = window.dataLayer || [];
    for (var i = dl.length - 1; i >= 0; i--) {
      if (dl[i] && dl[i].event === origem) {
        if (!dl[i].lead_id) dl[i].lead_id = novoId();
        return dl[i].lead_id;
      }
    }
    return novoId();
  }
  function enviar(corpo, tentativa) {
    return fetch(WEBHOOK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: corpo, keepalive: true })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return true; })
      .catch(function (err) {
        // Uma nova tentativa em 3 s. Falhou de novo: avisa no console e conta no GA4 (evento
        // envio_lead_falhou), para a diferença entre conversões e negócios no CRM ter explicação.
        if (!tentativa) return new Promise(function (ok) { setTimeout(ok, 3000); }).then(function () { return enviar(corpo, 1); });
        if (window.console) console.warn('[leads] não foi possível enviar o lead:', err && err.message);
        try { (window.dataLayer = window.dataLayer || []).push({ event: 'envio_lead_falhou' }); } catch (e) {}
        return false;
      });
  }

  window.nucleoLead = function (d) {
    d = d || {};
    var origem = texto(d.origem, 40);
    var lead = /^lead_/.test(origem);
    var herda = !lead && ultimo; // o complemento herda a pessoa e o id do último lead
    var p = herda ? {
      nome: ultimo.nome, email: ultimo.email, empresa: ultimo.empresa, telefone: ultimo.telefone, investimento: ultimo.investimento
    } : {
      nome: texto(d.nome, 120),
      email: texto(d.email, 160).toLowerCase(),
      empresa: texto(d.empresa, 120),
      telefone: telefone(d.telefone),
      investimento: texto(d.investimento, 120)
    };
    p.page = location.href.slice(0, 500);
    p.servico = location.pathname;
    p.timestamp = new Date().toISOString();
    p.origem = origem;
    p.tipo = lead ? 'lead' : 'complemento';
    p.lead_id = herda ? ultimo.lead_id : (lead ? idDoEvento(origem) : novoId());
    for (var i = 0; i < EXTRAS.length; i++) {
      var k = EXTRAS[i];
      if (d[k] !== undefined && d[k] !== null && d[k] !== '') p[k] = texto(d[k], LONGOS[k] || 300);
    }
    for (var j = 0; j < CAMPANHA.length; j++) p[CAMPANHA[j]] = campanha(CAMPANHA[j]);
    p.entrada = sessao('entrada');
    p.referrer = sessao('referrer');
    p.ga_client_id = cookie('_ga').replace(/^GA\d+\.\d+\./, '');
    p.fbp = cookie('_fbp');
    p.fbc = cookie('_fbc');
    p.gcl_aw = cookie('_gcl_aw');
    if (lead) ultimo = p;
    if (!HOST_PRODUCAO && !TESTE) {
      if (window.console) console.info('[leads] não enviado (host de teste):', p);
      return Promise.resolve(false);
    }
    if (TESTE && !TESTE_CRM) p.teste = true;
    return enviar(JSON.stringify(p), 0);
  };
})();
