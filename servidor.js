// Servidor do Aprova ou Cai: entrega o jogo, guarda contas e o ranking. Sem dependências.
const http = require('node:http'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm'), zlib = require('node:zlib'), crypto = require('node:crypto'), { promisify } = require('node:util');
const { DatabaseSync } = require('node:sqlite');
const PORTA = process.env.PORT || 3000, PASTA = process.env.DADOS || path.join(__dirname, 'dados-locais'), PUB = path.join(__dirname, 'publico');
fs.mkdirSync(PASTA, { recursive: true });
const db = new DatabaseSync(path.join(PASTA, 'jogo.db'));
db.exec(`PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=3000;
CREATE TABLE IF NOT EXISTS conta(id INTEGER PRIMARY KEY, apelido TEXT NOT NULL, chave TEXT NOT NULL UNIQUE, senha TEXT NOT NULL, criada INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS sessao(hash TEXT PRIMARY KEY, conta INTEGER NOT NULL REFERENCES conta(id) ON DELETE CASCADE, vence INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS partida(id TEXT PRIMARY KEY, projeto TEXT NOT NULL, texto TEXT NOT NULL, via TEXT NOT NULL, inicio INTEGER NOT NULL, usada INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS resultado(conta INTEGER NOT NULL REFERENCES conta(id) ON DELETE CASCADE, chave TEXT NOT NULL, nome TEXT NOT NULL, pontos INTEGER NOT NULL, dif INTEGER NOT NULL, via TEXT NOT NULL, limpo INTEGER NOT NULL, quando INTEGER NOT NULL, PRIMARY KEY(conta, chave));
CREATE TABLE IF NOT EXISTS lei(chave TEXT PRIMARY KEY, dados TEXT NOT NULL, ia INTEGER NOT NULL, quando INTEGER NOT NULL);`);

try { db.exec('ALTER TABLE partida ADD COLUMN notas TEXT'); } catch {}
// As mesmas regras do jogo rodam aqui: é o servidor que calcula os pontos, não o celular de quem joga
const regras = vm.createContext({});
vm.runInContext(['dados', 'motor', 'arcos', 'contexto', 'analise'].map(f => fs.readFileSync(path.join(PUB, f + '.js'), 'utf8').replace(/if \(typeof module[\s\S]*$/, '')).join('\n') +
  '\n;globalThis.R={recusa,analisar,pedidoIA,lerIA:(t,j)=>JSON.stringify(lerIA(t,JSON.parse(j))),semAcento,PROJETOS,VIAS,pontos:(p,via,sem,crimes)=>pontos({livre:p,via,sem,crimes})};', regras);
const R = regras.R;

const scrypt = promisify(crypto.scrypt), sha = t => crypto.createHash('sha256').update(t).digest('hex');
async function cifrar(s) { const sal = crypto.randomBytes(16); return sal.toString('hex') + ':' + (await scrypt(s, sal, 32)).toString('hex'); }
async function confere(s, g) { const [a, b] = g.split(':'); return crypto.timingSafeEqual(await scrypt(s, Buffer.from(a, 'hex'), 32), Buffer.from(b, 'hex')); }
const FALSA = '00'.repeat(16) + ':' + '00'.repeat(32);

const baldes = new Map();
function limite(chave, max, ms) { const t = Date.now(), b = baldes.get(chave); if (!b || b.fim < t) { baldes.set(chave, { n: 1, fim: t + ms }); return true; } return ++b.n <= max; }
setInterval(() => { const t = Date.now(); for (const [k, b] of baldes) if (b.fim < t) baldes.delete(k); db.prepare('DELETE FROM sessao WHERE vence < ?').run(t); db.prepare('DELETE FROM partida WHERE inicio < ?').run(t - 30 * 864e5); }, 600000).unref();

const FEIO = /(estupr|pedof|hitler|nazi|macac[oa]|viad|sapat[ao]o|traveco|crioul|\bkkk\b|neguinh|put[ao]|caralh|bucet|cuz[ai]o|porra)/;
class Erro extends Error { constructor(c, t) { super(t); this.codigo = c; } }
function quem(req) { const m = /(?:^|; )s=([a-f0-9]{64})/.exec(req.headers.cookie || ''); if (!m) return null; return db.prepare('SELECT c.id, c.apelido FROM sessao s JOIN conta c ON c.id = s.conta WHERE s.hash = ? AND s.vence > ?').get(sha(m[1]), Date.now()) || null; }
function abrirSessao(req, res, id) { const t = crypto.randomBytes(32).toString('hex'); db.prepare('INSERT INTO sessao VALUES (?,?,?)').run(sha(t), id, Date.now() + 180 * 864e5); biscoito(req, res, t, 180 * 86400); }
function biscoito(req, res, v, s) { res.setHeader('Set-Cookie', `s=${v}; Path=/; HttpOnly; SameSite=Lax; Max-Age=${s}${req.headers['x-forwarded-proto'] === 'https' ? '; Secure' : ''}`); }

const bloqueados = () => new Set((process.env.BLOQUEADOS || '').split(',').map(t => R.semAcento(t.trim())).filter(Boolean));
let guardado = { t: 0 };
function ranking() {
  if (Date.now() - guardado.t < 5000) return guardado.r;
  // Soma os 10 melhores projetos de cada pessoa, para não valer repetir lei fácil cem vezes
  const l = db.prepare(`SELECT c.id, c.apelido, c.chave, SUM(r.pontos) pontos, COUNT(*) leis, MAX(r.pontos) maior,
    (SELECT nome FROM resultado x WHERE x.conta = c.id ORDER BY pontos DESC, quando LIMIT 1) lei, MIN(r.quando) desde
    FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY conta ORDER BY pontos DESC) n FROM resultado) r JOIN conta c ON c.id = r.conta WHERE r.n <= 10 GROUP BY c.id`).all().filter(x => !bloqueados().has(x.chave));
  const r = { pontos: [...l].sort((a, b) => b.pontos - a.pontos || a.desde - b.desde), dificil: [...l].sort((a, b) => b.maior - a.maior || b.pontos - a.pontos) };
  guardado = { t: Date.now(), r }; return r;
}
const posicao = id => ranking().pontos.findIndex(x => x.id === id) + 1;

// ---------- IA: lê a lei e escreve o conteúdo dela. Sem chave, sem cota ou com erro, o jogo usa a própria análise ----------
const MODELOS_IA = (process.env.IA_MODELOS || 'gemini-3.5-flash-lite,gemini-3.1-flash-lite').split(',').map(s => s.trim()).filter(Boolean), IA_POR_DIA = +process.env.IA_POR_DIA || 450, IA_URL = process.env.IA_URL || 'https://generativelanguage.googleapis.com';
let usoIA = { dia: '', n: 0, pausa: 0 }; const emCurso = new Map();
const chaveLei = t => R.semAcento(t).replace(/[^a-z0-9$%]+/g, ' ').trim();
function acharLei(t) { const l = db.prepare('SELECT dados, ia FROM lei WHERE chave = ?').get(chaveLei(t)); return l ? { ...JSON.parse(l.dados), ia: l.ia } : null; }
async function chamarIA(texto) {
  const chave = process.env.GEMINI_API_KEY, dia = new Date().toISOString().slice(0, 10); if (usoIA.dia !== dia) usoIA = { dia, n: 0, pausa: 0 };
  if (!chave || usoIA.n >= IA_POR_DIA || Date.now() < usoIA.pausa) return null;
  for (const m of MODELOS_IA) { usoIA.n++;
    try {
      const r = await fetch(`${IA_URL}/v1beta/models/${encodeURIComponent(m)}:generateContent`, { method: 'POST', signal: AbortSignal.timeout(22000), headers: { 'Content-Type': 'application/json', 'x-goog-api-key': chave }, body: JSON.stringify({ contents: [{ role: 'user', parts: [{ text: R.pedidoIA(texto) }] }], generationConfig: { responseMimeType: 'application/json', temperature: 1, maxOutputTokens: 6000 } }) });
      if (!r.ok) { console.error('IA respondeu', r.status, 'no modelo', m); if (r.status === 429) usoIA.pausa = Date.now() + 60000; continue; }
      const j = await r.json(), t = (j.candidates?.[0]?.content?.parts || []).filter(x => !x.thought).map(x => x.text || '').join(''); if (!t) { console.error('IA sem texto:', j.candidates?.[0]?.finishReason || j.promptFeedback?.blockReason); continue; }
      const c = t.slice(t.indexOf('{'), t.lastIndexOf('}') + 1); JSON.parse(c); usoIA.pausa = 0; return c;
    } catch (e) { console.error('IA falhou no modelo', m, e.name); } }
  return null;
}
async function lerLei(texto) {
  const k = chaveLei(texto), g = acharLei(texto); if (g && (g.ia || !process.env.GEMINI_API_KEY)) return g; if (emCurso.has(k)) return emCurso.get(k);
  const p = (async () => { const c = await chamarIA(texto); const lei = c ? JSON.parse(R.lerIA(texto, c)) : JSON.parse(JSON.stringify(R.analisar(texto))); if (lei.recusa) return lei;
    db.prepare('INSERT INTO lei VALUES (?,?,?,?) ON CONFLICT(chave) DO UPDATE SET dados=excluded.dados, ia=excluded.ia, quando=excluded.quando').run(k, JSON.stringify(lei), lei.ia ? 1 : 0, Date.now()); return lei; })().finally(() => emCurso.delete(k));
  emCurso.set(k, p); return p;
}

// Guarda na partida quanto a lei valia quando o mandato começou, para a conta não mudar no meio
const notas = p => ({ livre: true, nome: p.nome, desc: p.desc, pts: p.pts, dif: p.dif });
const API = {
  'POST /api/analisar': async (req, res, b, ip) => {
    const t = String(b.texto || '').slice(0, 220); if (t.trim().length < 6) throw new Erro(400, 'Escreva pelo menos uma frase curta.'); const r = R.recusa(t); if (r) return { recusa: r };
    if (!limite('ia' + ip, 25, 36e5)) return { lei: R.analisar(t) }; const l = await lerLei(t); return l.recusa ? { recusa: l.recusa } : { lei: l };
  },
  'GET /api/eu': req => { const c = quem(req); return c ? { apelido: c.apelido, posicao: posicao(c.id) } : {}; },
  'GET /api/ranking': req => { const c = quem(req), r = ranking(), f = l => l.slice(0, 50).map(x => ({ apelido: x.apelido, pontos: x.pontos, leis: x.leis, maior: x.maior, lei: x.lei, eu: !!c && c.id === x.id })); return { pontos: f(r.pontos), dificil: f(r.dificil), total: r.pontos.length, posicao: c ? posicao(c.id) : 0 }; },
  'POST /api/criar': async (req, res, b, ip) => {
    if (!limite('criar' + ip, 8, 36e5)) throw new Erro(429, 'Muitas contas criadas daqui. Tente mais tarde.');
    const ap = String(b.apelido || '').trim(), se = String(b.senha || '');
    if (!/^[\p{L}\d][\p{L}\d _.-]{1,16}[\p{L}\d]$/u.test(ap)) throw new Erro(400, 'O apelido precisa ter de 3 a 18 letras ou números.');
    if (se.length < 6 || se.length > 100) throw new Erro(400, 'A senha precisa ter pelo menos 6 caracteres.');
    const k = R.semAcento(ap); if (FEIO.test(k.replace(/[ _.-]/g, '')) || R.recusa(ap)) throw new Erro(400, 'Esse apelido não pode aparecer no ranking. Escolha outro.');
    if (db.prepare('SELECT 1 FROM conta WHERE chave = ?').get(k)) throw new Erro(409, 'Esse apelido já tem dono. Se for você, toque em "Já tenho conta".');
    const h = await cifrar(se); let id; try { id = db.prepare('INSERT INTO conta(apelido, chave, senha, criada) VALUES (?,?,?,?)').run(ap, k, h, Date.now()).lastInsertRowid; } catch { throw new Erro(409, 'Esse apelido já tem dono.'); }
    abrirSessao(req, res, id); return { apelido: ap };
  },
  'POST /api/entrar': async (req, res, b, ip) => {
    const k = R.semAcento(String(b.apelido || '').trim()).slice(0, 40); if (!limite('entrar' + ip, 20, 9e5) || !limite('conta' + k, 15, 9e5)) throw new Erro(429, 'Muitas tentativas. Espere 15 minutos.');
    const c = db.prepare('SELECT * FROM conta WHERE chave = ?').get(k), ok = await confere(String(b.senha || '').slice(0, 100), c ? c.senha : FALSA);
    if (!c || !ok) throw new Erro(401, 'Apelido ou senha errados.'); abrirSessao(req, res, c.id); return { apelido: c.apelido };
  },
  'POST /api/sair': (req, res) => { const m = /(?:^|; )s=([a-f0-9]{64})/.exec(req.headers.cookie || ''); if (m) db.prepare('DELETE FROM sessao WHERE hash = ?').run(sha(m[1])); biscoito(req, res, '', 0); return {}; },
  'POST /api/apagar': (req, res) => { const c = quem(req); if (!c) throw new Erro(401, 'Entre na conta primeiro.'); db.prepare('DELETE FROM conta WHERE id = ?').run(c.id); guardado.t = 0; biscoito(req, res, '', 0); return {}; },
  'POST /api/partida': (req, res, b, ip) => {
    if (!limite('partida' + ip, 60, 36e5)) throw new Erro(429, 'Muitas partidas seguidas.');
    const via = String(b.via), id = String(b.projeto), texto = String(b.texto || '').slice(0, 220); if (!Object.hasOwn(R.VIAS, via)) throw new Erro(400, 'Partida inválida.');
    if (id === 'livre') { if (texto.trim().length < 6 || R.recusa(texto)) throw new Erro(400, 'Projeto recusado.'); } else if (!R.PROJETOS.some(p => p.id === id)) throw new Erro(400, 'Partida inválida.');
    const pid = crypto.randomUUID(); db.prepare('INSERT INTO partida(id, projeto, texto, via, inicio, notas) VALUES (?,?,?,?,?,?)').run(pid, id, texto, via, Date.now(), id === 'livre' ? JSON.stringify(notas(acharLei(texto) || R.analisar(texto))) : null); return { id: pid };
  },
  'POST /api/resultado': (req, res, b) => {
    const c = quem(req); if (!c) throw new Erro(401, 'Entre na conta pra aparecer no ranking.');
    const g = db.prepare('SELECT * FROM partida WHERE id = ?').get(String(b.id)); if (!g || g.usada) throw new Erro(409, 'Esse resultado já foi enviado.');
    if (Date.now() - g.inicio < 45000) throw new Erro(400, 'Partida rápida demais pra valer no ranking.');
    const p = g.projeto === 'livre' ? (g.notas ? JSON.parse(g.notas) : R.analisar(g.texto)) : R.PROJETOS.find(x => x.id === g.projeto), sem = Math.max(1, Math.min(14, b.semana | 0)), cr = Math.max(0, b.crimes | 0), pts = R.pontos(p, g.via, sem, cr), k = R.semAcento(p.livre ? p.desc : p.nome).replace(/[^a-z0-9]+/g, ' ').trim();
    db.prepare('UPDATE partida SET usada = 1 WHERE id = ?').run(g.id);
    db.prepare('INSERT INTO resultado VALUES (?,?,?,?,?,?,?,?) ON CONFLICT(conta, chave) DO UPDATE SET pontos=excluded.pontos, via=excluded.via, limpo=excluded.limpo, quando=excluded.quando WHERE excluded.pontos > pontos').run(c.id, k, p.nome, pts, p.dif, g.via, cr ? 0 : 1, Date.now());
    guardado.t = 0; return { pontos: pts, posicao: posicao(c.id) };
  }
};

const TIPOS = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', svg: 'image/svg+xml', png: 'image/png' }, arquivos = {};
for (const f of fs.readdirSync(PUB)) { const e = f.split('.').pop(); if (!TIPOS[e]) continue; const c = fs.readFileSync(path.join(PUB, f)); arquivos['/' + f] = { c, gz: e === 'png' ? null : zlib.gzipSync(c, { level: 9 }), tipo: TIPOS[e], etag: '"' + sha(c).slice(0, 20) + '"' }; }
arquivos['/'] = arquivos['/index.html'];
function corpo(req) { return new Promise((ok, no) => { let t = ''; req.setEncoding('utf8'); req.on('data', d => { t += d; if (t.length > 4000) { no(new Erro(413, 'Muito grande.')); req.destroy(); } }); req.on('end', () => { try { const j = JSON.parse(t || '{}'); ok(j && typeof j === 'object' ? j : {}); } catch { no(new Erro(400, 'Pedido inválido.')); } }); req.on('error', no); }); }

http.createServer(async (req, res) => {
  const url = req.url.split('?')[0], ip = req.headers['x-real-ip'] || req.socket.remoteAddress;
  res.setHeader('X-Content-Type-Options', 'nosniff'); res.setHeader('Referrer-Policy', 'same-origin'); res.setHeader('X-Frame-Options', 'DENY');
  res.setHeader('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'");
  const json = (c, o) => { res.writeHead(c, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }); res.end(JSON.stringify(o)); };
  try {
    if (url === '/saude') { db.prepare('SELECT 1').get(); return json(200, { ok: true }); }
    if (url.startsWith('/api/')) {
      const f = Object.hasOwn(API, req.method + ' ' + url) && API[req.method + ' ' + url]; if (!f) return json(404, { erro: 'Não encontrado.' });
      if (!limite('geral' + ip, 240, 6e4)) return json(429, { erro: 'Calma! Tente de novo em um minuto.' });
      let b = {}; if (req.method === 'POST') { const o = req.headers.origin; if ((o && new URL(o).host !== req.headers.host) || !/^application\/json/.test(req.headers['content-type'] || '')) return json(403, { erro: 'Pedido recusado.' }); b = await corpo(req); }
      return json(200, await f(req, res, b, ip));
    }
    const a = Object.hasOwn(arquivos, url) && arquivos[url]; if (!a || !['GET', 'HEAD'].includes(req.method)) { res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('Página não encontrada'); }
    const h = { 'Content-Type': a.tipo, ETag: a.etag, 'Cache-Control': 'no-cache', Vary: 'Accept-Encoding' }; if (req.headers['if-none-match'] === a.etag) { res.writeHead(304, h); return res.end(); }
    const gz = a.gz && /gzip/.test(req.headers['accept-encoding'] || ''); if (gz) h['Content-Encoding'] = 'gzip'; res.writeHead(200, h); res.end(req.method === 'HEAD' ? undefined : gz ? a.gz : a.c);
  } catch (e) { if (res.headersSent) return; if (e instanceof Erro) return json(e.codigo, { erro: e.message }); console.error(e); json(500, { erro: 'Deu um problema aqui. Tente de novo.' }); }
}).listen(PORTA, () => console.log('Aprova ou Cai no ar na porta ' + PORTA));
