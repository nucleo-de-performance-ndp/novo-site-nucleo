// Roda a função api/audit.js (escrita para a Vercel) num contêiner Node da VPS.
// O nginx da stack repassa POST /api/audit para cá. Sem dependências: Node 22 já tem fetch.
// O código da função vem da versão ativa (/srv/somosnucleo/current/api); o deploy.sh reinicia
// o serviço a cada versão nova, para carregar o código novo.
'use strict';
const http = require('http');
const handler = require('/srv/somosnucleo/current/api/audit.js');

const MAX = 64 * 1024;

http.createServer((req, res) => {
  if (req.url.split('?')[0] !== '/api/audit') { res.statusCode = 404; return res.end(); }
  let corpo = '';
  let grande = false;
  req.setEncoding('utf8');
  req.on('data', (parte) => {
    corpo += parte;
    if (corpo.length > MAX) { grande = true; req.destroy(); }
  });
  req.on('end', () => {
    if (grande) return;
    // Mesmo contrato da Vercel: req.body já vem lido; res.status(c).json(o).
    try { req.body = corpo ? JSON.parse(corpo) : {}; } catch (e) { req.body = corpo; }
    res.status = (c) => { res.statusCode = c; return res; };
    res.json = (o) => {
      res.setHeader('Content-Type', 'application/json; charset=utf-8');
      res.end(JSON.stringify(o));
      return res;
    };
    Promise.resolve()
      .then(() => handler(req, res))
      .catch((e) => {
        console.error('[api/audit]', e && e.message);
        if (!res.headersSent) res.status(500).json({ error: 'Falha ao gerar a auditoria.' });
      });
  });
}).listen(3000, () => console.log('api/audit ouvindo na porta 3000'));
