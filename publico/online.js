// CONTA E RANKING GERAL. Só funciona no site próprio (window.SITE); fora dele, o jogo segue sem isso.
const NET = {
  ligado: !!window.SITE, eu: null,
  async pedir(m, u, b) { const r = await fetch('/api/' + u, { method: m, headers: b ? { 'Content-Type': 'application/json' } : {}, body: b ? JSON.stringify(b) : undefined }), j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.erro || 'Sem conexão. Tente de novo.'); return j; },
  async quem() { if (!this.ligado) return; try { const r = await this.pedir('GET', 'eu'); this.eu = r.apelido || null; } catch {} }
};
NET.quem();
