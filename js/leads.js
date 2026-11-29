/* Leads da Núcleo: entrega os dados dos formulários ao n8n, que grava na planilha "[NDP] leads" e
 * cria o negócio no RD CRM (fluxo "Formulários_NDP"). É o mesmo webhook e o mesmo formato do site
 * antigo (nucleodeperformance.com.br): nome, email, empresa, telefone "(11) 98765-4321", investimento,
 * page, servico, timestamp, UTMs, gclid, fbclid e msclkid.
 *
 * Uso nas páginas, depois de validar o formulário:
 *   window.nucleoLead && window.nucleoLead({ origem: 'lead_contato_site', nome: ..., email: ..., telefone: ..., ... })
 * Os campos que o n8n ainda não usa (origem, cargo, site, mensagem, pergunta_ia, qualificado...) seguem
 * junto e ficam no histórico da execução.
 *
 * Só envia nos domínios de produção (somosnucleo.ai e nucleo-lps-geo.vercel.app), para teste não virar
 * negócio no CRM. Em outro host, o que seria enviado aparece no console. ?lead_teste força o envio.
 * As UTMs e os IDs de clique da chegada ficam guardados na sessão pelo js/medicao.js (que roda em todas
 * as páginas), para o lead que navega antes de preencher.
 *
 * O mesmo arquivo existe em landing-pages/js/leads.js, para o deploy antigo das LPs. Mantenha os dois iguais.
 */
(function () {
  'use strict';
  if (window.nucleoLead) return;

  var WEBHOOK = 'https://hookauto.nucleodeperformance.com.br/webhook/lp-clientes';
  var CAMPANHA = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid', 'msclkid'];
  var EXTRAS = ['cargo', 'site', 'mensagem', 'faixa_faturamento', 'qualificado', 'pergunta_ia', 'dominio'];
  var PRODUCAO = /(^|\.)somosnucleo\.ai$|^nucleo-lps-geo\.vercel\.app$/.test(location.hostname) ||
    /[?&]lead_teste\b/.test(location.search);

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
  function campanha(k) {
    var url = '';
    try { url = new URLSearchParams(location.search).get(k) || ''; } catch (e) {}
    if (url) return url.slice(0, 300);
    try { return sessionStorage.getItem('nucleo_' + k) || ''; } catch (e) { return ''; }
  }
  function enviar(corpo, tentativa) {
    return fetch(WEBHOOK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: corpo, keepalive: true })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return true; })
      .catch(function (err) {
        // Uma nova tentativa em 3 s. Falhou de novo: fica o aviso no console (o n8n também tem monitor de erros).
        if (!tentativa) return new Promise(function (ok) { setTimeout(ok, 3000); }).then(function () { return enviar(corpo, 1); });
        if (window.console) console.warn('[leads] não foi possível enviar o lead:', err && err.message);
        return false;
      });
  }

  window.nucleoLead = function (d) {
    d = d || {};
    var p = {
      nome: texto(d.nome, 120),
      email: texto(d.email, 160).toLowerCase(),
      empresa: texto(d.empresa, 120),
      telefone: telefone(d.telefone),
      investimento: texto(d.investimento, 120),
      page: location.href.slice(0, 500),
      servico: location.pathname,
      timestamp: new Date().toISOString(),
      origem: texto(d.origem, 40)
    };
    for (var i = 0; i < EXTRAS.length; i++) {
      if (d[EXTRAS[i]] !== undefined && d[EXTRAS[i]] !== null && d[EXTRAS[i]] !== '') p[EXTRAS[i]] = texto(d[EXTRAS[i]], EXTRAS[i] === 'mensagem' ? 2000 : 300);
    }
    for (var j = 0; j < CAMPANHA.length; j++) p[CAMPANHA[j]] = campanha(CAMPANHA[j]);
    if (!PRODUCAO) {
      if (window.console) console.info('[leads] não enviado (host de teste):', p);
      return Promise.resolve(false);
    }
    return enviar(JSON.stringify(p), 0);
  };
})();
