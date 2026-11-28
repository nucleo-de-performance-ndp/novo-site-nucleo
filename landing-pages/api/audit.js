// Ponte entre a landing e o auditor oficial (seo-geo-auditor).
// O auditor não libera CORS, então o navegador do lead chama esta função,
// que repassa os campos e devolve o id da auditoria criada.
const AUDITOR = "https://seo-geo-auditor-self.vercel.app";

module.exports = async (req, res) => {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Use POST." });
  }
  const b = typeof req.body === "string" ? JSON.parse(req.body || "{}") : (req.body || {});
  const url = String(b.url || "").trim();
  if (!url) return res.status(400).json({ error: "Informe uma URL." });
  const payload = {
    url,
    brand: b.brand ? String(b.brand).slice(0, 120) : undefined,
    strategicKeywords: b.strategicKeywords ? String(b.strategicKeywords).slice(0, 1500) : undefined,
    context: b.context ? String(b.context).slice(0, 4000) : undefined,
    country: "br",
    locationName: "Brazil",
    language: "pt",
  };
  try {
    const r = await fetch(AUDITOR + "/api/audit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.id) return res.status(r.status >= 400 ? r.status : 502).json({ error: j.error || "Falha ao gerar a auditoria." });
    return res.status(200).json({ id: j.id, url: AUDITOR + "/audit/" + j.id + "?as=lead" });
  } catch (e) {
    return res.status(502).json({ error: "Auditor indisponível." });
  }
};
