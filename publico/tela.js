// TELAS E CLIQUES
{
const $ = id => document.getElementById(id);
const esc = t => String(t).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const guarda = { ler(k, d) { try { const v = localStorage.getItem('aoc_' + k); return v ? JSON.parse(v) : d; } catch { return d; } }, por(k, v) { try { localStorage.setItem('aoc_' + k, JSON.stringify(v)); } catch {} } };
let E = null, aba = 'pol', tela = 'inicio', projAtual = null, conversa = null, evento = null, seg = guarda.ler('seg', 0), ultimo = 0, pulou = false, resVoto = null;
const calmo = matchMedia('(prefers-reduced-motion:reduce)').matches;

/* ---------- retratos ---------- */
const escuro = (h, f) => '#' + [1, 3, 5].map(i => Math.round(parseInt(h.slice(i, i + 2), 16) * f).toString(16).padStart(2, '0')).join('');
function retrato(c, humor = 0, fundo = '#c9d3f7') {
  const p = c.pele, s = escuro(p, .8), h = c.cor, b = escuro(p, .62), r = c.roupa, r2 = escuro(r, .78);
  const atras = { longo: `<path d="M27 44q-4-30 23-30t23 30l3 32H24z" fill="${h}"/>`, chanel: `<path d="M28 42q-3-28 22-28t22 28l2 18H26z" fill="${h}"/>`, cacheado: `<path d="M24 46c-7-6-3-14 1-16 0-9 8-12 12-13 6-7 20-7 26 0 5 1 12 5 12 13 5 3 8 10 1 16 ${c.fem ? '5 6 3 16-4 18H28c-7-2-9-12-4-18' : '-4 4-6 4-6 4H30s-2 0-6-4'}z" fill="${h}"/>`, coque: `<circle cx="50" cy="13" r="9" fill="${escuro(h, .9)}"/><path d="M29 42q-2-27 21-27t21 27z" fill="${h}"/>` }[c.cabelo] || '';
  const frente = {
    curto: `<path d="M31 38q-1-22 19-22t19 22q-3-10-9-12-10 3-20 0-6 2-9 12z" fill="${h}"/>`, longo: `<path d="M31 41q0-25 19-25t19 25q-5-14-16-17-4 11-22 17z" fill="${h}"/>`, chanel: `<path d="M31 41q0-25 19-25t19 25q-3-12-8-14-16 1-26-1-3 4-4 15z" fill="${h}"/>`,
    cacheado: `<path d="M31 37q2-19 19-19t19 19q-4-9-9-9-5 3-10 0-5 3-10 0-6 1-9 9z" fill="${h}"/>`, coque: `<path d="M31 39q0-23 19-23t19 23q-5-13-19-13T31 39z" fill="${h}"/>`, lado: `<path d="M31 38q-2-22 18-22 21 0 20 23-2-9-7-12-14 2-22-4-6 5-9 15z" fill="${h}"/>`, penteado: `<path d="M31 37q-3-24 20-23 20 0 18 23-3-11-8-12-12 1-21 0-6 2-9 12z" fill="${h}"/><path d="M36 21q12-7 27 0" stroke="${escuro(h, 1.6)}" stroke-width="1.4" fill="none"/>`,
    calvo: `<path d="M31 44q-3-8 0-15 1 6 3 9zM69 44q3-8 0-15-1 6-3 9z" fill="${h}"/><path d="M40 21q8-4 15 0" stroke="#fff" stroke-opacity=".45" stroke-width="3" stroke-linecap="round" fill="none"/>`, raspado: `<path d="M31 37q0-21 19-21t19 21q-4-11-19-11T31 37z" fill="${h}" opacity=".82"/>`,
    chapeu: `<path d="M18 30q32-9 64 0-8 7-32 7t-32-7z" fill="#a67c45"/><path d="M34 28q1-19 9-18 7 3 14 0 8-1 9 18-16 4-32 0z" fill="#c79a5b"/><path d="M34 25q16 4 32 0v4q-16 4-32 0z" fill="#5d4322"/>` }[c.cabelo];
  const boca = humor > 0 ? 'M42 55q8 7 16 0' : humor < 0 ? 'M43 58q7-5 14 0' : 'M43 56q7 1.500 14 0', sob = humor < 0 ? ['M37 36l9 3', 'M63 36l-9 3'] : humor > 0 ? ['M37 36q4-3 9-1', 'M63 36q-4-3-9-1'] : ['M37 37l9-1', 'M63 37l-9-1'];
  return `<svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path fill="${fundo}" d="M-60-60h220v220H-60z"/>${atras}<path d="M42 56h16v18H42z" fill="${s}"/><path d="M8 102q2-26 26-31l16 9 16-9q24 5 26 31z" fill="${r}"/><path d="M50 80l16-9q24 5 26 31H50z" fill="${r2}"/>` +
    (c.gravata ? `<path d="M40 70l10 12 10-12 3 4-13 28-13-28z" fill="#fff"/><path d="M47 81h6l3 21H44z" fill="${c.gravata}"/>` : c.renda ? '<path d="M41 71h18l5 31H36z" fill="#fff"/><path d="M42 78h16M41 84h18M40 90h20M39 96h22" stroke="#cfd1dc" stroke-width="1.600"/>' : `<path d="M42 70q8 9 16 0l-2 7q-6 6-12 0z" fill="${s}"/>`) +
    `<ellipse cx="31" cy="44" rx="3.600" ry="5" fill="${s}"/><ellipse cx="69" cy="44" rx="3.600" ry="5" fill="${s}"/><path d="M31 38q0-20 19-20t19 20q1 14-6 22-6 7-13 7t-13-7q-7-8-6-22z" fill="${p}"/><path d="M55 18.500q14 3 14 19.500 1 14-6 22-6 7-13 7 12-10 12-26 0-14-7-22.500z" fill="${s}" opacity=".55"/>` +
    (c.barba ? `<path d="M31.500 46q3 7 9 6 9-3 19 0 6 1 9-6 0 9-5.500 14.500Q57 68 50 68t-13-7.500Q32 55 31.500 46z" fill="${h}" opacity=".9"/>` : '') + frente +
    `<path d="${sob[0]}M${sob[1].slice(1)}" stroke="${c.cabelo === 'calvo' ? h : escuro(h, .85)}" stroke-width="2.200" stroke-linecap="round" fill="none"/><ellipse cx="42" cy="42" rx="2" ry="2.400" fill="#1a1414"/><ellipse cx="58" cy="42" rx="2" ry="2.400" fill="#1a1414"/><path d="M50 42l-2.500 7.500h4" stroke="${b}" stroke-width="1.500" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="${boca}" stroke="${c.fem ? '#a33a3a' : c.barba ? '#f0d6c6' : b}" stroke-width="2.200" stroke-linecap="round" fill="none"/>` +
    (c.oculos ? '<g fill="#fff" fill-opacity=".22" stroke="#20243f" stroke-width="1.700"><rect x="35" y="37" width="13" height="10" rx="4"/><rect x="52" y="37" width="13" height="10" rx="4"/><path d="M48 41h4" fill="none"/></g>' : '') + (c.brinco ? '<circle cx="31" cy="52" r="2.200" fill="#ffc91f"/><circle cx="69" cy="52" r="2.200" fill="#ffc91f"/>' : '') + '</svg>';
}
const humorPol = k => E.gente[k].rel >= 55 ? 1 : E.gente[k].rel < 22 ? -1 : 0, humorPovo = g => E.grupos[g] >= 55 ? 1 : E.grupos[g] < 25 ? -1 : 0;

/* ---------- plenário de 513 cadeiras ---------- */
const ORDEM = ['ivone', 'renata', 'baixo', 'paiva', 'augusto', 'heitor', 'otavio'], CADEIRAS = (() => {
  const R = Array.from({ length: 11 }, (_, i) => 80 + i * 11), tot = R.reduce((a, b) => a + b, 0), n = R.map(r => Math.round(513 * r / tot)); n[10] += 513 - n.reduce((a, b) => a + b, 0);
  const l = []; R.forEach((r, i) => { for (let j = 0; j < n[i]; j++) { const a = Math.PI * (1 - (j + .5) / n[i]); l.push([200 + r * Math.cos(a), 199 - r * Math.sin(a), a, r]); } });
  l.sort((a, b) => b[2] - a[2] || a[3] - b[3]); let p = 0; const bl = {}; for (const k of ORDEM) { const t = k === 'baixo' ? BAIXO : GENTE[k].votos; bl[k] = l.slice(p, p + t).map((_, i) => p + i); p += t; } return { l, bl }; })();
for (const id of ['hemi', 'hemiV']) $(id).innerHTML = CADEIRAS.l.map(c => `<circle cx="${c[0].toFixed(1)}" cy="${c[1].toFixed(1)}" r="4"/>`).join('') + (id === 'hemi' ? '<text id="hN" x="200" y="176" font-size="62" font-weight="800"></text><text id="hT" x="200" y="196" font-size="17" font-weight="700"></text>' : '');
function pintar(id, b) { const cs = $(id).querySelectorAll('circle'); for (const k of ORDEM) CADEIRAS.bl[k].forEach((n, i, a) => { const v = i < b[k].sim ? 's' : i >= a.length - b[k].nao ? 'n' : ''; if (cs[n].getAttribute('class') !== v) cs[n].setAttribute('class', v); }); }

/* ---------- navegação ---------- */
function ir(t) { tela = t; for (const s of ['inicio', 'criar', 'jogo', 'votacao', 'fim']) $(s).hidden = s !== t; scrollTo(0, 0); if (t === 'inicio') { const s = atualizar(guarda.ler('E', null)); $('bCont').hidden = !(s && s.v === 4 && !s.fim); } }
// Mandato começado na versão anterior continua valendo, só ganha os textos novos
function atualizar(e) { if (e && e.pegas == null) e.pegas = 0; if (e && e.livre && !e.livre.mentira && e.v === 4) { const n = analisar(e.livre.desc); e.livre.mentira = n.mentira; for (const k of ['bolso', 'patria']) e.livre.args[k][0] = n.args[k][0]; } if (e && e.v === 3) { if (e.livre) { const n = analisar(e.livre.desc); for (const k of ['perg', 'boas', 'ruins', 'frase', 'mentira']) e.livre[k] = n[k]; for (const k in e.livre.args) e.livre.args[k][0] = n.args[k][0]; } e.v = 4; } return e; }
const salvar = () => guarda.por('E', E);
const dlg = $('folha');
function folha(h) { dlg.innerHTML = h; if (!dlg.open) dlg.showModal(); dlg.focus({ preventScroll: true }); dlg.scrollTop = 0; }
function fecharFolha() { if (dlg.open) dlg.close(); }
dlg.addEventListener('close', () => { if (dlg.open) return; conversa = null; if (tela === 'jogo' && E) { if (E.fim) return acabou(); desenhar(); setTimeout(pedirApoio, 350); } });
dlg.addEventListener('cancel', e => { if (dlg.querySelector('[data-trava]')) e.preventDefault(); });
const mud = m => m && m.length ? `<div class="mud">${m.map(x => `<span class="${x.bom ? '' : 'r'}">${esc(x.t)} ${x.d > 0 ? '+' : '−'}${Math.abs(x.d)}</span>`).join('')}</div>` : '';
const cena = (c, h, n, s) => `<div class="cena">${retrato(c, h, '#2a47c0')}<div><h3>${esc(n)}</h3><small>${esc(s)}</small></div></div>`;
const cenaPol = k => cena(GENTE[k].cara, humorPol(k), GENTE[k].nome, GENTE[k].cargo + ' · ' + GENTE[k].partido);
const barra = (v, cor) => `<div class="bar"><i style="width:${lim(v)}%;background:${cor}"></i></div>`;
const embaralha = a => a.map(x => [Math.random(), x]).sort((x, y) => x[0] - y[0]).map(x => x[1]);

/* ---------- criar projeto ---------- */
const medidor = d => `<span class="nivel" aria-label="Dificuldade ${d} de 6">${[1, 2, 3, 4, 5, 6].map(i => `<i class="${i <= d ? 'on' : ''}"></i>`).join('')}</span>`;
$('prontos').innerHTML = PROJETOS.map(p => `<button data-a="pronto" data-v="${p.id}"><span>${p.nome}</span><em>${p.pts} pts</em>${medidor(p.dif)}</button>`).join('');
let viaEsc = 'pl';
function parecer(p) {
  projAtual = p; const m = p.motivos || { feriado: ['mexe com o horário de todas as empresas'], sus: ['quem vota é justamente quem perde a mordomia'], salario: ['ninguém sabe de onde sai o dinheiro'], internet: ['quase todo mundo é contra'], vitalicio: ['acaba com a eleição pra presidente'], mortal: ['tem gente morrendo no texto', 'nem o Paiva quer aparecer na foto'] }[p.id];
  $('listaProntos').hidden = $('fProj').hidden = true; $('titCriar').textContent = 'Sua lei está escolhida';
  $('parecer').innerHTML = `<div style="display:grid;gap:18px"><div class="parecer"><p style="font-size:18px">${esc(p.desc && p.livre ? p.desc : p.nome)}</p><div><h2>${NIVEL[p.dif]}</h2><div style="margin-top:8px">${medidor(p.dif)}</div></div>
  <ul>${m.map(x => `<li>${esc(maiuscula(x))}</li>`).join('')}</ul><div class="trio"><div><b>${p.pts}</b><span>pontos</span></div><div><b>${Math.round(GRUPOS_ID.reduce((s, g) => s + p.apoio[g] * POVO[g].peso, 0))}%</b><span>do povo gosta hoje</span></div><div><b>${p.inc}%</b><span>de chance de o STF barrar</span></div></div></div>
  <div><h3>Como você vai tentar aprovar?</h3><p class="sub" style="margin:4px 0 12px">Cada jeito tem uma regra. Os mais arriscados multiplicam os seus pontos. Na primeira vez, vá de projeto de lei.</p><div class="vias">${Object.entries(VIAS).map(([k, v]) => `<label><input type="radio" name="via" value="${k}" ${k === viaEsc ? 'checked' : ''}><span><b>${v.nome} · pontos ×${String(v.mult).replace('.', ',')}</b><small>${v.desc}</small></span></label>`).join('')}</div></div>
  <div><label for="nomeP">Seu nome de presidente</label><input type="text" id="nomeP" maxlength="24" autocomplete="off" value="${esc(guarda.ler('nome', ''))}" placeholder="Como vai sair nas manchetes"></div>
  <div class="bts"><button class="p" data-a="comecar">Começar o mandato</button><button data-a="outro">Escolher outro projeto</button></div></div>`;
  scrollTo(0, 0);
}
function limparCriar() { projAtual = null; $('parecer').innerHTML = ''; $('listaProntos').hidden = $('fProj').hidden = false; $('titCriar').textContent = 'Qual lei você quer aprovar?'; $('erroProj').hidden = true; }
const semResposta = ms => new Promise((_, n) => setTimeout(() => n(new Error('tempo')), ms));
async function analisarTexto(txt) {
  const erro = t => { $('erroProj').textContent = t; $('erroProj').hidden = false; };
  $('erroProj').hidden = true; if (txt.trim().length < 6) return erro('Escreva pelo menos uma frase curta.');
  const r = recusa(txt); if (r) return erro(r);
  const b = $('bAnalisar'); b.disabled = true; b.textContent = 'A equipe está lendo…'; let p = null;
  const parar = m => { b.disabled = false; b.textContent = 'Mandar pra análise'; erro(m); };
  try {
    if (NET.ligado) { const j = await Promise.race([NET.pedir('POST', 'analisar', { texto: txt }), semResposta(30000)]); if (j.recusa) return parar(j.recusa); if (j.lei) p = j.lei; }
    else { const ia = window.claude && claude.use ? await Promise.race([claude.use('sample'), semResposta(2500)]) : null;
      if (ia) { const x = lerIA(txt, await Promise.race([ia.json(pedidoIA(txt), { modelTier: 'default' }), semResposta(60000)])); if (x.recusa) return parar(x.recusa); p = x; } }
  } catch {}
  b.disabled = false; b.textContent = 'Mandar pra análise'; parecer(p || analisar(txt));
}
$('fProj').addEventListener('submit', e => { e.preventDefault(); document.activeElement.blur(); analisarTexto($('txtProj').value); });

/* ---------- tela principal ---------- */
const ABAS = { pol: 'Políticos', povo: 'Povo', gab: 'Gabinete', jor: 'Jornal' };
const posicao = b => { const t = b.sim + b.nao; return b.sim > b.nao && b.sim > 0 ? ['fav', `${b.sim} a favor`] : b.nao > 0 ? ['con', `${b.nao} contra`] : ['ind', 'em cima do muro']; };
function desenhar() {
  const p = proj(E), v = VIAS[E.via], c = contar(E), hoje = passa(E, c), stf = nivelRisco(riscoSTF(E));
  $('semana').textContent = `Semana ${E.sem} de ${v.prazo}`; $('acoes').innerHTML = [0, 1, 2].map(i => `<i class="${i < E.ac ? 'on' : ''}"></i>`).join('') + `${E.ac} ${E.ac === 1 ? 'ação' : 'ações'}`;
  $('nomep').textContent = resumir(E.nomeProj, 70); pintar('hemi', c.b); $('hN').textContent = c.sim; $('hT').textContent = E.via === 'pec' ? 'de 308' : 'a favor';
  $('legenda').innerHTML = `<span><i style="background:var(--simp)"></i><b>${c.sim}</b> sim</span><span><i style="background:var(--naop)"></i><b>${c.nao}</b> não</span><span><i style="background:#5a70cf"></i><b>${c.aus}</b> no muro</span>`;
  $('barras').innerHTML = `<div><span>Sua aprovação <b>${Math.round(E.aprov)}%</b></span>${barra(E.aprov, E.aprov < 26 ? 'var(--naop)' : 'var(--simp)')}</div><div><span>Suspeita <b>${Math.round(E.susp)}%</b></span>${barra(E.susp, E.susp > 60 ? 'var(--naop)' : 'var(--sol)')}</div>`;
  $('grana').innerHTML = `<span>Verba <b>R$ ${E.limpo} mi</b></span><span>Caixa 2 <b>R$ ${E.sujo} mi</b></span><span>STF barrar: <b>${stf}</b></span>`;
  $('abas').innerHTML = Object.entries(ABAS).map(([k, t]) => `<button role="tab" data-a="aba" data-v="${k}" aria-selected="${k === aba}">${t}</button>`).join('');
  $('vista').innerHTML = { pol: vPol, povo: vPovo, gab: vGab, jor: vJor }[aba](c);
  $('bVotar').textContent = E.via === 'dec' ? 'Assinar o decreto' : 'Votar agora'; $('bVotar').className = hoje ? 'az' : ''; $('bFechar').textContent = E.sem >= v.prazo ? 'Encerrar o prazo' : 'Fechar a semana'; $('bFechar').className = E.ac ? '' : 'p';
}
function vPol(c) {
  const a = pautado(E) ? '' : `<p class="sub">Augusto Lacerda ainda não aceitou pôr o projeto na pauta. Sem ele, o texto morre na gaveta.</p>`;
  return a + `<div class="lista">${Object.keys(GENTE).map(k => { const g = GENTE[k], x = E.gente[k], ps = g.votos ? posicao(c.b[k]) : k === 'helena' ? ['ind', 'julga o projeto'] : ['ind', 'investiga você'];
    return `<button class="gente" data-a="ficha" data-v="${k}">${retrato(g.cara, humorPol(k))}<strong>${g.nome}</strong><small>${g.votos ? `${g.cargo}, puxa ${g.votos} votos` : g.cargo}</small><span class="tag ${ps[0]}">${ps[1]}${x.sumiu ? ' · sumiu' : x.total ? ' · cedeu totalmente' : x.cala ? ' · calou de medo' : x.coag ? ' · com medo de você' : x.ameacado ? ' · você ameaçou' : x.acordo ? ' · fez acordo' : ''}</span><span class="m">Relação ${barra(x.rel, 'var(--azul)')}</span></button>`; }).join('')}</div>`;
}
function vPovo() {
  return `<p class="sub">${Math.round(apoioPovo(E))}% do povo apoia o projeto. Descubra o que convence cada um: quem muda de ideia puxa os vizinhos, e o povo puxa 80 deputados sem líder.</p><div class="lista">${Object.keys(POVO).map(g => { const x = POVO[g], a = Math.round(E.grupos[g]);
    return `<button class="gente" data-a="povo" data-v="${g}">${retrato(x.cara, humorPovo(g), '#f3d9a6')}<strong>${x.nome}, ${x.idade}</strong><small>${maiuscula(x.quem)}</small><small>${x.grupo}: ${Math.round(x.peso * 100)}% do país</small><span class="m">${barra(a, a >= 50 ? 'var(--sim)' : 'var(--terra)')}<b>${a}%</b></span></button>`; }).join('')}</div>`;
}
const ac = (a, t, s, custo, ok = true, risco) => `<button class="acao ${risco ? 'risco' : ''}" data-a="${a}" ${ok && E.ac > 0 ? '' : 'disabled'}><span>${t}</span><small>${s}</small><em>${custo}</em></button>`;
function vGab() {
  return ac('tv', 'Falar em rede nacional', 'Um argumento só, pro país inteiro. Agrada uns e irrita outros. Uma vez por semana.', '1 ação', E.tv !== E.sem) +
    ac('renome', 'Trocar o nome do projeto', E.renomeou ? 'Já foi feito. Trocar de novo ia dar na cara.' : 'Mesma lei, embalagem nova. Só dá pra fazer uma vez.', '1 ação', !E.renomeou) +
    ac('verba', 'Cortar gasto e juntar verba', 'Entra R$ 7 milhões limpos. Servidores não gostam.', '1 ação') +
    ac('fumaca', 'Soltar uma cortina de fumaça', 'O país discute uma bobagem e esquece da investigação.', '1 ação') +
    ac('caixa2', 'Fazer caixa 2', 'Entra R$ 8 milhões que ninguém pode ver.', '1 ação', true, 1) +
    ac('influ', 'Pagar influenciador por fora', 'Um grupo do povo muda de ideia "naturalmente".', '1 ação, caixa 2 R$ 3 mi', E.sujo >= 3, 1);
}
const vJor = () => `<ul class="jornal">${E.jornal.map(j => `<li><small>Semana ${j.s}</small>${esc(j.t)}</li>`).join('')}</ul>`;
const resumo = (tit, txt, m, extra = '') => folha(`<div class="fx"><h2>${esc(tit)}</h2>${txt ? `<p style="font-size:19px">${esc(txt)}</p>` : ''}${mud(m)}${extra}<div class="bts"><button class="p" data-a="ok">Continuar</button></div></div>`);
const x0 = k => E.gente[k], retratoArco = k => cena(GENTE[k].cara, -1, GENTE[k].nome, GENTE[k].cargo);
const gastar = () => { if (E.ac < 1) return false; E.ac--; return true; };

/* ---------- ficha e conversa ---------- */
function ficha(k) {
  const g = GENTE[k], x = E.gente[k], b = (a, t, s, c, ok, r) => ac(a + '" data-v="' + k, t, s, c, ok, r), n = g.nome.split(' ')[0];
  const pi = [x.inv > 0 ? g.quer : 0, x.inv > 1 ? HONTXT[x.hon] + ' ' + g.perfil + ' ' + nervos(x) : 0, x.inv > 2 ? 'Segredo: ' + g.segredo[x.seg] : 0], pos = x.ameacado && x.jantAm < 3 && !x.total;
  const jan = x.sumiu ? '' : pos ? b('labia', `${['Primeiro', 'Segundo', 'Terceiro'][x.jantAm]} jantar depois da ameaça`, 'Leve na lábia ou mostre que é sério, até a pessoa ceder.', '1 ação', true) : b('jantar', x.jant < 2 ? 'Convidar pra jantar' : 'Chamar pra um café', x.jant < 2 ? 'Conheça a história da pessoa e defenda o seu projeto.' : 'Uma conversa rápida pra usar outro argumento.', '1 ação', true);
  folha(cenaPol(k) + `<div class="fx"><p class="sit"><b>Hoje:</b> ${situacao(E, k)}${g.votos && !x.sumiu ? ` Está ${convencido(k)}% convencid${g.cara.fem ? 'a' : 'o'} do projeto.` : ''}</p><p>${g.bio}</p><p><b>Ligações:</b> ${g.laco}</p><div class="pistas">${pi.map((t, i) => t ? `<p>${t}</p>` : `<p class="v">${['O que essa pessoa quer?', 'Como ela reage a dinheiro e a ameaça?', 'Que segredo ela esconde?'][i]}</p>`).join('')}</div>
  <div style="display:grid;gap:8px">${jan}
  ${x.inv < 3 ? b('investiga', 'Mandar investigar', 'Descobre a próxima pista.', '1 ação, R$ 1 mi', E.limpo >= 1) : ''}
  ${x.ameacado && !x.sumiu ? b('vigia', `Mandar vigiar ${n}`, x.coag ? 'Está com medo mesmo ou está fingindo?' : 'Descobre o que a pessoa pretende fazer.', '1 ação, R$ 1 mi', E.limpo >= 1) : ''}
  ${x.inv > 0 && !x.sumiu ? b('acordo', g.acordo.t, x.acordo ? 'Acordo fechado.' : 'Dar o que a pessoa quer, à luz do dia.', `1 ação, R$ ${g.acordo.custo} mi`, !x.acordo && E.limpo >= g.acordo.custo) : ''}
  ${x.sumiu ? '' : b('suborno', 'Oferecer dinheiro', x.pago ? 'Já está no bolso.' : E.sujo < 6 ? 'Falta caixa 2.' : 'Leve num envelope.', '1 ação, caixa 2 R$ 6 mi', !x.pago && E.sujo >= 6, 1)}
  ${x.sumiu ? '' : b('ameaca', 'Ameaçar', x.ameacado ? 'Você já ameaçou. Pra apertar mais, convide pra jantar.' : E.ameacas > 1 ? 'Já correm histórias sobre você. Fica cada vez mais perigoso.' : 'Uma vez só. Cada um reage de um jeito, e nem sempre na hora.', '1 ação', !x.ameacado, 1)}</div>
  <button data-a="ok">Fechar</button></div>`);
}
const listaArgs = (acao, chave) => Object.keys(ARGS).map(a => `<button class="op" data-a="${acao}" data-v="${a}"><b>${ARGS[a]}${ehBlefe(a) ? ' · blefe' : ''}${E.usados[chave + '|' + a] ? ' (já usou)' : ''}</b>${esc(proj(E).args[a][0])}</button>`).join('');
const local = t => `<p class="local">${t}</p>`;
function falaAbre(k) { const s = GENTE[k].votos ? simpatia(E, k) : 60 - riscoSTF(E), a = GENTE[k].abre; return esc((s >= 46 ? a.favor : s >= 20 ? a.meio : a.contra).replace('{p}', E.nomeProj.length < 60 ? E.nomeProj : proj(E).curto)); }
function rodada() {
  const { k, d, r } = conversa;
  if (d && r < d.b.length) { const [f, o] = d.b[r]; conversa.ops = embaralha(o); return folha(cenaPol(k) + `<div class="fx" data-trava>${r === 0 ? local(d.onde) : ''}<p class="balao">${f || falaAbre(k)}</p>${conversa.ops.map((x, i) => `<button class="op" data-a="resp" data-v="${i}"><b>${x[0]}</b>${x[1]}</button>`).join('')}</div>`); }
  folha(cenaPol(k) + `<div class="fx" data-trava><p class="balao">${d ? 'Agora, sobre o seu projeto. ' : ''}${esc(proj(E).perg[k])}</p>${listaArgs('argPol', k)}</div>`);
}
const convencido = k => Math.round(lim(simpatia(E, k) / 60 * 100));
// O que mudou depois da conversa e o que dá pra fazer agora
function saldo(k) {
  const x = E.gente[k], g = GENTE[k], n = g.nome.split(' ')[0], l = [];
  if (g.votos) { const c = convencido(k), a = conversa && conversa.antes != null ? conversa.antes : c, b = contar(E).b[k];
    l.push(`${n} estava <b>${a}%</b> convencid${g.cara.fem ? 'a' : 'o'} e agora está <b>${c}%</b>. ` + (b.sim >= g.votos ? `A bancada inteira, ${g.votos} votos, está com você.` : b.sim ? `Já são ${b.sim} dos ${g.votos} votos da bancada.` : 'A partir de 65%, os votos começam a virar.')); }
  if (x.inv > 0 && !x.acordo) l.push(`${g.quer} Dá pra oferecer isso em troca, na ficha.`); else if (x.acordo) l.push('O acordo de vocês continua valendo.');
  return `<div class="saldo">${l.map(t => `<p>${t}</p>`).join('')}</div>`;
}
const medidorMedo = k => `<div><div style="display:flex;justify-content:space-between;font-size:15px"><span>Medo de você</span><b>${Math.round(x0(k).pressao)}%</b></div><div class="bar" style="background:#e2ded2"><i style="width:${x0(k).pressao}%;background:var(--terra)"></i></div></div>`;
function rodadaLabia() {
  const { k, r, j } = conversa, x = x0(k), op = embaralha(Object.keys(LABIAS[j][r])), bravo = x.efetivo > 50;
  const f = j ? LABIA_ABRE[j][r][bravo ? 1 : 0] : r === 0 ? GENTE[k].pos : r === 1 ? 'E o que mudou de lá pra cá? Porque eu continuo olhando pra trás quando ando na rua.' : 'Tá. E a partir de amanhã, como fica entre nós dois?';
  const onde = ['Um lugar discreto. A pessoa chegou, olhou as saídas e só depois sentou.', 'O mesmo lugar, a mesma mesa. Desta vez a pessoa já estava te esperando.', 'O restaurante está vazio. Você mandou fechar.'][j];
  folha(cena(GENTE[k].cara, -1, GENTE[k].nome, `${j + 1}º jantar depois da ameaça`) + `<div class="fx" data-trava>${r === 0 ? local(onde) : ''}<p class="balao">${f}</p>${op.map(o => `<button class="op" data-a="respLabia" data-v="${o}"><b>${LABIA_NOME[o]}</b>${LABIAS[j][r][o][0]}</button>`).join('')}${medidorMedo(k)}</div>`);
}

/* ---------- cliques ---------- */
const A = {
  novo() { limparCriar(); ir('criar'); }, inicio() { ir('inicio'); }, continuar() { E = atualizar(guarda.ler('E', null)); if (E && E.v === 4) { ir('jogo'); desenhar(); } },
  pronto(v) { parecer(PROJETOS.find(p => p.id === v)); }, outro() { limparCriar(); scrollTo(0, 0); }, voltar() { if (projAtual) A.outro(); else ir('inicio'); },
  comecar() { const n = $('nomeP').value.trim() || 'Fulano'; guarda.por('nome', n); viaEsc = document.querySelector('[name=via]:checked').value; E = novaPartida(projAtual.livre ? projAtual : projAtual.id, viaEsc, n); aba = 'pol'; salvar(); abrirPartida(E); ir('jogo'); desenhar(); if (!guarda.ler('viu', 0)) { guarda.por('viu', 1); A.como(); } },
  como() { folha(`<div class="fx"><h2>Como jogar</h2><p><b>Você tem 3 ações por semana.</b> Use pra jantar, investigar, negociar, convencer o povo ou aprontar.</p><p><b>Políticos.</b> Seis deles puxam 433 votos. Descubra a história de cada um, o que querem e com quem se dão.</p><p><b>Blefe.</b> Duas respostas são sempre mentira. Quem confia em você, quem gosta do assunto e quem está num bom momento da conversa acredita mais. Se te pegarem, sua palavra vale menos.</p><p><b>Ameaça.</b> Funciona com alguns e explode com outros. A reação demora, e quem ameaça todo mundo fica conhecido. Depois de ameaçar, use os jantares pra apertar ou pra acalmar.</p><p><b>Povo.</b> Cada pessoa se convence por um motivo diferente. Repetir o mesmo argumento cansa.</p><p><b>Supremo e polícia.</b> Helena pode derrubar a lei depois de aprovada. Aurélio decide o quanto investigam você.</p><p><b>Você cai se</b> a aprovação chegar a 14% ou a suspeita chegar a 100%.</p><div class="bts"><button class="p" data-a="ok">Entendi</button></div></div>`); },
  ok() { fecharFolha(); }, menu() { folha(`<div class="fx"><h2>Menu</h2><div class="bts"><button data-a="como">Como jogar</button><button data-a="ranking">Ranking</button><button data-a="sair">Sair (o mandato fica salvo)</button><button class="p" data-a="ok">Voltar ao jogo</button></div></div>`); },
  sair() { salvar(); tela = 'inicio'; fecharFolha(); ir('inicio'); },
  aba(v) { aba = v; desenhar(); const y = document.querySelector('.abas').offsetTop; if (scrollY > y) scrollTo(0, y); },
  ficha(v) { ficha(v); },
  jantar(k) { if (!gastar()) return; const x = E.gente[k]; conversa = { k, d: GENTE[k].cenas[x.jant] || null, r: 0, antes: convencido(k) }; x.jant++; salvar(); rodada(); },
  resp(i) { const o = conversa.ops[+i], k = conversa.k, m = aplicar(E, { p: { [k]: o[3] }, susp: o[4] }); conversa.r++; conversa.clima = (conversa.clima || 0) + (o[3] >= 8 ? 1 : o[3] < 0 ? -1 : 0); if (conversa.r === 3 && x0(k).inv < 1) x0(k).inv = 1; salvar(); folha(cenaPol(k) + `<div class="fx" ${E.fim ? '' : 'data-trava'}><p class="balao meu">${o[1]}</p><p class="balao">${o[2]}</p>${mud(m)}<div class="bts"><button class="p" data-a="${E.fim ? 'ok' : 'segue'}">Continuar</button></div></div>`); },
  segue() { rodada(); },
  argPol(a) { const k = conversa.k, r = convencerPolitico(E, k, a, conversa.clima || 0); salvar(); const f = r.fala ? r.fala : r.repetiu ? 'O senhor já usou esse argumento comigo.' + (r.bom ? ' Mas eu continuo achando que faz sentido.' : '') : respostaArg(proj(E), a, r.bom); folha(cenaPol(k) + `<div class="fx"><p class="balao meu">${esc(proj(E).args[a][0])}</p><p class="balao">${f}</p>${mud(r.m)}${saldo(k)}<div class="bts"><button class="p" data-a="ok">Encerrar conversa</button></div></div>`); },
  investiga(k) { if (!gastar()) return; const r = investigar(E, k); salvar(); resumo('Relatório reservado', r.t, r.m); },
  acordo(k) { if (!gastar()) return; const r = fazerAcordo(E, k); salvar(); resumo('Negócio fechado', r.t, r.m); },
  suborno(k) { if (!gastar()) return; const r = subornar(E, k); salvar(); resumo('O envelope', r.t, r.m); },
  vigia(k) { if (!gastar()) return; const r = vigiar(E, k); salvar(); resumo('O que descobriram', r.t, r.m); },
  ameaca(k) { const x = x0(k), n = GENTE[k].nome.split(' ')[0]; conversa = { k }; folha(cenaPol(k) + `<div class="fx"><h2>Como você vai ameaçar?</h2><p>Só dá pra fazer uma vez com ${n}. A reação de verdade pode demorar uma ou duas semanas.</p>${x.inv > 1 ? `<div class="pistas"><p>${GENTE[k].perfil} ${nervos(x)}</p></div>` : '<p class="sub">Você ainda não investigou como essa pessoa reage. É um tiro no escuro.</p>'}${Object.keys(AMEACAS).map(a => `<button class="op" data-a="faz" data-v="${a}" ${a === 'segredo' && x.inv < 3 ? 'disabled' : ''}><b>${AMEACAS[a].t}</b>${a === 'segredo' && x.inv < 3 ? 'Você ainda não descobriu o segredo.' : AMEACAS[a].x}</button>`).join('')}<button data-a="ok">Desistir</button></div>`); },
  faz(tp) { const k = conversa.k; if (!gastar()) return; const r = ameacar(E, k, tp); salvar(); const n = GENTE[k].nome.split(' ')[0];
    folha(cena(GENTE[k].cara, r.ironia ? 1 : -1, GENTE[k].nome, 'Você acabou de ameaçar') + `<div class="fx" ${r.ironia ? 'data-trava' : ''}><p class="balao meu">${r.fala}</p><p style="font-size:19px">${r.t}</p>${mud(r.m)}${r.extra.map(e => `<p class="sub">${e}</p>`).join('')}<div class="bts">${r.ironia ? '<button class="p" data-a="serio" data-v="0">Rir junto e deixar pra lá</button><button data-a="serio" data-v="1">Deixar claro que é sério</button>' : `<button class="p" data-a="ok">Esperar o que ${n} vai fazer</button>`}</div></div>`); },
  serio(v) { const r = insistir(E, conversa.k, v === '1'); salvar(); resumo(v === '1' ? 'Não era brincadeira' : 'Era só uma piada', r.t, r.m); },
  labia(k) { if (!gastar()) return; conversa = { k, r: 0, j: x0(k).jantAm, conf: 0, firmes: 0 }; salvar(); rodadaLabia(); },
  respLabia(o) { const { k, r, j } = conversa, ok = falaLabia(E, k, o); if (o === 'firme') conversa.firmes++; else conversa.conf += ok ? 1 : -1; conversa.r++; const fim = conversa.r >= LABIAS[j].length, l = LABIAS[j][r][o]; let f = null; if (fim) f = fimLabia(E, k, conversa.conf, conversa.firmes); salvar();
    folha(cena(GENTE[k].cara, ok ? 0 : -1, GENTE[k].nome, `${j + 1}º jantar depois da ameaça`) + `<div class="fx" ${fim ? '' : 'data-trava'}><p class="balao meu">${l[0]}</p><p class="balao">${ok ? l[1] : l[2]}</p>${fim ? `<p style="font-size:19px">${f.t}</p>${mud(f.m)}` : medidorMedo(k)}<div class="bts"><button class="p" data-a="${fim ? 'ok' : 'segueLabia'}">Continuar</button></div></div>`); },
  segueLabia() { rodadaLabia(); },
  povo(g) { const x = POVO[g]; conversa = { g }; folha(cena(x.cara, humorPovo(g), `${x.nome}, ${x.idade}`, `${maiuscula(x.quem)} · ${Math.round(E.grupos[g])}% de apoio`) + `<div class="fx"><p>${x.dica}</p><p class="balao">${esc(proj(E).perg[g])}</p>${E.ac ? listaArgs('argPovo', g) : '<p class="sub">Suas ações desta semana acabaram.</p>'}<button data-a="ok">Agora não</button></div>`); },
  argPovo(a) { if (!gastar()) return; const g = conversa.g, x = POVO[g], r = convencerGrupo(E, g, a); salvar(); folha(cena(x.cara, r.q === 0 ? 1 : r.q === 2 ? -1 : 0, `${x.nome}, ${x.idade}`, x.quem) + `<div class="fx"><p class="balao meu">${esc(proj(E).args[a][0])}</p><p class="balao">${r.fala}</p>${mud(r.m)}<div class="bts"><button class="p" data-a="ok">Continuar</button></div></div>`); },
  tv() { folha(`<div class="fx"><h2>Rede nacional</h2><p>O país inteiro vai ouvir a mesma resposta. Uma jornalista pergunta:</p><p class="balao">${esc(proj(E).perg.tv)}</p>${listaArgs('argTv', 'tv')}<button data-a="ok">Agora não</button></div>`); },
  argTv(a) { if (!gastar()) return; const m = pronunciamento(E, a); salvar(); resumo(E.jornal[0].t, '', m); },
  renome() { folha(`<div class="fx"><h2>Novo nome, mesma lei</h2>${proj(E).nomes.map((n, i) => `<button class="op" data-a="nome" data-v="${i}">${esc(n[0])}</button>`).join('')}<button data-a="ok">Deixar como está</button></div>`); },
  nome(i) { if (!gastar()) return; const m = renomear(E, +i); salvar(); resumo(E.nomeProj, 'A gráfica já está imprimindo os cartazes.', m); },
  verba() { if (!gastar()) return; const m = arrumarVerba(E, false); salvar(); resumo('Tesoura passada', 'Cortaram o cafezinho de três ministérios. A revolta foi maior que a economia.', m); },
  caixa2() { if (!gastar()) return; const m = arrumarVerba(E, true); salvar(); resumo('Dinheiro sem nome', 'Uma empresa de eventos emitiu nota por uma festa que não aconteceu.', m); },
  fumaca() { if (!gastar()) return; const m = fumaca(E); salvar(); resumo(E.jornal[0].t, 'O país passou três dias discutindo isso.', m); },
  influ() { folha(`<div class="fx"><h2>Quem precisa mudar de ideia?</h2>${Object.keys(POVO).map(g => `<button class="op" data-a="influG" data-v="${g}">${POVO[g].grupo} (${Math.round(E.grupos[g])}%)</button>`).join('')}<button data-a="ok">Desistir</button></div>`); },
  influG(g) { if (!gastar()) return; const m = influenciador(E, g); salvar(); resumo('"Gente, vocês não vão acreditar"', 'O vídeo parece espontâneo. O recibo, nem tanto.', m); },
  fechar() { if (E.ac > 0 && !E.confirmou) { E.confirmou = E.sem; return folha(`<div class="fx"><h2>Ainda sobra${E.ac > 1 ? 'm' : ''} ${E.ac} ${E.ac > 1 ? 'ações' : 'ação'}</h2><p>Ação não usada se perde na virada da semana.</p><div class="bts"><button class="p" data-a="ok">Voltar e usar</button><button data-a="fechar">Fechar mesmo assim</button></div></div>`); }
    E.confirmou = 0; const r = fecharSemana(E); salvar(); evento = r.ev; if (r.acabou && !E.fim) { fecharFolha(); return votacao(); }
    if (E.fim) { fecharFolha(); return acabou(); }
    const n = r.nota.map(t => `<p>${esc(t)}</p>`).join('');
    if (r.ev) return folha((r.ev.arco ? retratoArco(r.ev.arco.k) : '') + `<div class="fx" data-trava>${n}<p class="sub">Semana ${E.sem}</p><h2>${r.ev.t}</h2><p style="font-size:19px">${r.ev.x}</p>${r.ev.o.map((o, i) => `<button class="op" data-a="evento" data-v="${i}">${o[0]}</button>`).join('')}</div>`);
    if (n) return folha(`<div class="fx"><h2>Semana ${E.sem}</h2>${n}<div class="bts"><button class="p" data-a="ok">Trabalhar</button></div></div>`);
    fecharFolha(); aba = aba === 'jor' ? 'pol' : aba; desenhar(); scrollTo(0, 0); pedirApoio(); },
  evento(i) { const r = evento.arco ? resolverArco(E, evento.arco, evento.o[+i][1]) : resolverEvento(E, evento, +i); salvar(); resumo(evento.t, r.t, r.m); },
  votarAgora() { const c = contar(E), p = pautado(E), ok = passa(E, c), risco = nivelRisco(riscoSTF(E)); folha(`<div class="fx"><h2>${E.via === 'dec' ? 'Assinar o decreto agora?' : 'Levar pro plenário agora?'}</h2><p>${!p ? 'Augusto Lacerda ainda não pautou o projeto. Se for assim, ele vai pra gaveta e o mandato acaba.' : ok ? `Pela conta de hoje, passa: ${c.sim} sim, ${c.nao} não. Alguns votos podem mudar na hora.` : `Pela conta de hoje, não passa: ${c.sim} sim, ${c.nao} não.`}</p><p>Risco de o Supremo derrubar: <b>${risco}</b>.</p><p>Não tem volta. Votar antes do prazo rende mais pontos.</p><div class="bts"><button class="p" data-a="ok">Ainda não</button><button data-a="vota">${E.via === 'dec' ? 'Assinar' : 'Abrir a votação'}</button></div></div>`); },
  vota() { tela = 'x'; fecharFolha(); votacao(); }, pular() { pulou = true; },
  ranking(v) {
    const m = NET.ligado ? (typeof v === 'string' ? v : 'pontos') : 'meus', l = guarda.ler('rec', []), tot = l.reduce((s, r) => s + r.pts, 0);
    const seg = NET.ligado ? `<div class="seg">${[['pontos', 'Mais pontos'], ['dificil', 'Lei mais difícil'], ['meus', 'Só as minhas']].map(x => `<button data-a="ranking" data-v="${x[0]}" aria-pressed="${x[0] === m}">${x[1]}</button>`).join('')}</div>` : '';
    const conta = !NET.ligado ? (window.LINK_SITE ? `<p class="sub">O ranking geral fica no site: <a href="${window.LINK_SITE}" target="_blank" rel="noopener">${window.LINK_SITE.replace('https://', '')}</a></p>` : '') : NET.eu ? `<p class="sub">Você está como <b>${esc(NET.eu)}</b>.</p><button data-a="minhaConta">Minha conta</button>` : '<button class="az" data-a="conta" data-v="criar">Criar conta pra aparecer aqui</button>';
    const tela = c => folha(`<div class="fx"><h2>Ranking</h2>${seg}${c}${conta}<button class="p" data-a="ok">Fechar</button></div>`);
    if (m === 'meus') return tela(l.length ? `<p><b>${tot.toLocaleString('pt-BR')} pontos</b> em ${l.length} ${l.length > 1 ? 'leis aprovadas' : 'lei aprovada'}, guardadas neste aparelho.</p><ol class="rank">${l.map(r => `<li><span>${esc(r.nome)}<small>${VIAS[r.via].nome} · ${NIVEL[r.dif]}${r.limpo ? ' · sem crime' : ''}</small></span><b>${r.pts}</b></li>`).join('')}</ol>` : '<p>Você ainda não aprovou nada. Quanto mais absurda a lei, mais pontos ela vale.</p>');
    tela('<p id="carrega">Carregando…</p>');
    NET.pedir('GET', 'ranking').then(r => { if (!$('carrega')) return; const li = r[m];
      tela(li.length ? `<p class="sub">${m === 'pontos' ? 'Soma das 10 melhores leis de cada presidente.' : 'A lei mais difícil que cada presidente já aprovou.'}${r.posicao ? ` Você está em <b>${r.posicao}º</b> de ${r.total}.` : ''}</p><ol class="rank">${li.map((x, i) => `<li class="${x.eu ? 'eu' : ''}"><span><b>${i + 1}. ${esc(x.apelido)}</b><small>${m === 'pontos' ? `${x.leis} ${x.leis > 1 ? 'leis' : 'lei'}. A maior: ` : ''}${esc(x.lei)}</small></span><b>${(m === 'pontos' ? x.pontos : x.maior).toLocaleString('pt-BR')}</b></li>`).join('')}</ol>` : '<p>Ninguém aprovou nada ainda. O primeiro lugar está livre.</p>'); })
      .catch(e => { if ($('carrega')) $('carrega').textContent = e.message; });
  },
  conta(v) { const cr = v !== 'entrar'; folha(`<div class="fx"><h2>${cr ? 'Criar conta' : 'Entrar'}</h2><form id="fConta" data-modo="${cr ? 'criar' : 'entrar'}" style="display:grid;gap:14px"><div><label for="cAp">Apelido</label><input type="text" id="cAp" name="username" maxlength="18" autocomplete="username" autocapitalize="off" required></div><div><label for="cSe">Senha</label><input type="password" id="cSe" name="password" maxlength="100" autocomplete="${cr ? 'new-password' : 'current-password'}" required></div><div class="erro" id="cErro" role="alert" hidden></div><button class="p" id="cOk">${cr ? 'Criar conta' : 'Entrar'}</button></form>${cr ? '<p class="sub">Não pedimos e-mail nem telefone. Por isso, se você esquecer a senha, não dá pra recuperar. Use uma senha que não seja a do seu banco ou e-mail. Seu apelido e suas leis aprovadas aparecem pra todo mundo.</p>' : ''}<button data-a="conta" data-v="${cr ? 'entrar' : 'criar'}">${cr ? 'Já tenho conta' : 'Quero criar uma conta'}</button><button class="tx" data-a="ok">Agora não</button></div>`); },
  minhaConta() { folha(`<div class="fx"><h2>${esc(NET.eu)}</h2><p>O jogo guarda o seu apelido, a senha embaralhada e as leis que você aprovou. Mais nada.</p><div class="bts"><button data-a="sairConta">Sair da conta</button><button data-a="apagarConta">Apagar minha conta</button><button class="p" data-a="ok">Fechar</button></div></div>`); },
  async sairConta() { try { await NET.pedir('POST', 'sair', {}); } catch {} NET.eu = null; A.ranking(); },
  apagarConta() { folha(`<div class="fx"><h2>Apagar a conta?</h2><p>Você some do ranking e perde as leis enviadas. Não dá pra desfazer.</p><div class="bts"><button class="p" data-a="ok">Manter a conta</button><button data-a="apagarMesmo">Apagar pra sempre</button></div></div>`); },
  async apagarMesmo() { try { await NET.pedir('POST', 'apagar', {}); NET.eu = null; resumo('Conta apagada', 'Você saiu do ranking.', []); } catch (e) { resumo('Não deu certo', e.message, []); } },
  enviar() { NET.eu ? enviarResultado() : A.conta('criar'); },
  apoiar() { telaApoio(false); },
  async copiarPix(_, b) { let ok = true; try { await navigator.clipboard.writeText(APOIO.chave); } catch { ok = false; const r = document.createRange(); r.selectNodeContents($('chave')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); } b.textContent = ok ? 'Chave copiada. Valeu demais!' : 'Selecionei a chave: segure e copie'; },
  async copiarFim(_, b) { const f = E.fim, url = NET.ligado ? location.origin : window.LINK_SITE || '', t = `Presidente ${E.nome}: ${titulo(E)}\n"${resumir(proj(E).nome, 90)}"\n${f.sim != null ? `Placar: ${f.sim} sim x ${f.nao} não\n` : ''}${f.pontos ? f.pontos + ' pontos\n' : ''}Aprova ou Cai${url ? '\n' + url : ''}`; if (NET.ligado && navigator.share) { try { await navigator.share({ text: t }); return; } catch (e) { if (e.name === 'AbortError') return; } } try { await navigator.clipboard.writeText(t); b.textContent = 'Resultado copiado'; } catch { b.textContent = 'Não deu pra copiar. Tira um print!'; } }
};
document.addEventListener('click', e => { ultimo = Date.now(); const b = e.target.closest('[data-a]'); if (b && !b.disabled) A[b.dataset.a](b.dataset.v, b); });

/* ---------- votação ao vivo ---------- */
const NARRA = { ivone: 'A bancada sindical abre o painel', renata: 'Os progressistas registram presença', baixo: 'Os deputados sem líder olham pro celular antes de votar', paiva: 'O bloco de Sérgio Paiva começa a votar', augusto: 'Augusto Lacerda ajeita a gravata e vota', heitor: 'A bancada do campo vota junto', otavio: 'Os conservadores fecham a votação' };
const espera = ms => new Promise(r => setTimeout(r, ms));
async function votacao() {
  resVoto = votar(E); const nada = resVoto.gaveta; salvar(); if (nada) return acabou();
  pulou = calmo; ir('votacao'); $('vNome').textContent = resumir(E.nomeProj, 70); const cs = $('hemiV').querySelectorAll('circle'); cs.forEach(c => c.setAttribute('class', '')); let s = 0, n = 0, a = 0; const pl = () => { $('vS').textContent = s; $('vN').textContent = n; $('vA').textContent = a; }; pl(); $('bPular').textContent = 'Pular votação'; $('bPular').dataset.a = 'pular';
  $('narra').textContent = E.via === 'dec' ? 'Você assinou. Agora a Câmara decide se derruba.' : 'Está aberta a votação.'; await espera(pulou ? 0 : 1300);
  for (const k of [...ORDEM].sort((x, y) => Math.abs(resVoto.c.b[y].sim - resVoto.c.b[y].nao) - Math.abs(resVoto.c.b[x].sim - resVoto.c.b[x].nao))) {
    $('narra').textContent = resVoto.viradas.includes(k) ? `${GENTE[k].nome} pega o microfone: "Eu fui chantageado, gravei tudo, e voto não!"`.replace('chantageado', GENTE[k] && GENTE[k].cara.fem ? 'chantageada' : 'chantageado') : NARRA[k];
    const b = resVoto.c.b[k], l = CADEIRAS.bl[k], t = l.length, ord = embaralha(l.map((_, i) => i)); if (!pulou) await espera(resVoto.viradas.includes(k) ? 1700 : 500);
    for (let i = 0; i < t; i++) { const j = ord[i], v = j < b.sim ? 's' : j >= t - b.nao ? 'n' : ''; if (v === 's') s++; else if (v === 'n') n++; else a++; cs[l[j]].setAttribute('class', v); if (!pulou && i % 5 === 4) { pl(); await espera(45); } } pl();
  }
  const f = E.fim.tipo; $('narra').textContent = !resVoto.ok ? (E.via === 'dec' ? 'A Câmara derrubou o seu decreto.' : 'Rejeitado. Alguém começa a cantar no fundo do plenário.') : E.via === 'dec' ? 'A Câmara não conseguiu derrubar. Falta o Supremo.' : 'Aprovado na Câmara! Falta o Supremo.'; $('bPular').textContent = resVoto.ok ? 'Ouvir o Supremo' : 'Ver o que aconteceu'; $('bPular').dataset.a = 'pular'; A.pular = () => { A.pular = () => { pulou = true; }; acabou(); };
}
const FINS = {
  rejeitado: () => 'O painel fechou contra você. No dia seguinte, três ministros descobriram que sempre foram da oposição.', stf: () => 'Helena Furtado leu o voto por 4 horas. Na página 212, a sua lei deixou de existir.', gaveta: () => 'O projeto nunca foi votado. Augusto Lacerda usa a pasta pra nivelar uma mesa.',
  impeachment: () => 'O país foi pra rua e não voltou. Você saiu pela rampa com uma caixa de papelão e uma planta.', preso: () => E.fim.como ? 'Você ofereceu dinheiro pra polícia. O delegado Aurélio pagou a conta do jantar antes de te algemar.' : 'Bateram na porta às 6 da manhã. Você ainda estava de pijama, e a foto rodou o mundo.', aprovado: () => proj(E).fim };
function acabou() {
  fecharFolha(); const f = E.fim, p = proj(E), v = f.tipo === 'aprovado';
  if (v && !f.salvo) { f.salvo = 1; const l = guarda.ler('rec', []), ch = semAcento(p.nome), a = l.find(r => semAcento(r.nome) === ch), n = { nome: p.nome, pts: f.pontos, dif: p.dif, via: E.via, limpo: !E.crimes }; if (!a) l.push(n); else if (a.pts < n.pts) Object.assign(a, n); l.sort((x, y) => y.pts - x.pts); guarda.por('rec', l.slice(0, 50)); }
  salvar();
  $('fim').innerHTML = `<div class="cab" style="background:${v ? 'var(--azul)' : 'var(--terra)'}"><div class="meio"><h2>${titulo(E)}</h2><p>Presidente ${esc(E.nome)}, sobre "${esc(p.nome)}"</p></div></div><div class="meio corpo"><p>${esc(FINS[f.tipo]())}</p>${E.mortes ? `<p>${E.mortes === 1 ? 'Uma família enterrou alguém' : E.mortes + ' famílias enterraram alguém'} por causa desse projeto. O país ainda pergunta quem mandou.</p>` : ''}
  <div class="nums">${v ? `<div><b>${f.pontos}</b><span>pontos</span></div>` : `<div><b>${Math.min(E.sem, VIAS[E.via].prazo)}ª</b><span>semana</span></div>`}<div><b>${f.sim != null ? f.sim + '×' + f.nao : Math.round(E.susp) + '%'}</b><span>${f.sim != null ? 'sim e não' : 'de suspeita'}</span></div><div><b>${E.crimes}</b><span>${E.crimes === 1 ? 'crime cometido' : 'crimes cometidos'}</span></div></div>
  ${v && !E.crimes ? '<p class="sub">Bônus de 25% por aprovar sem cometer crime.</p>' : ''}<div id="noRank"></div><div class="bts"><button class="p" data-a="novo">Tentar outro projeto</button><button data-a="copiarFim">${NET.ligado && navigator.share ? 'Compartilhar resultado' : 'Copiar resultado'}</button><button data-a="ranking">Ranking</button><button class="tx" data-a="apoiar">Apoiar o jogo</button></div></div>`;
  ir('fim'); mostrarRank(); setTimeout(pedirApoio, 2500);
}

/* ---------- conta e ranking ---------- */
async function abrirPartida(e) { if (!NET.ligado) return; try { const p = proj(e), r = await NET.pedir('POST', 'partida', { projeto: p.id, texto: p.livre ? p.desc : '', via: e.via }); e.pid = r.id; if (E === e) salvar(); } catch {} }
function mostrarRank() {
  const c = $('noRank'); if (!c || !NET.ligado || E.fim.tipo !== 'aprovado') return;
  if (E.fim.pos) c.innerHTML = `<p class="sit">Você está em <b>${E.fim.pos}º lugar</b> no ranking geral.</p>`;
  else if (!E.pid) c.innerHTML = '<p class="sub">Esta partida começou sem internet, então não vale pro ranking geral.</p>';
  else if (NET.eu && !E.fim.erro) enviarResultado(); else c.innerHTML = `${E.fim.erro ? `<p class="erro" style="margin-bottom:10px">${esc(E.fim.erro)}</p>` : ''}<button class="az" style="width:100%" data-a="enviar">${NET.eu ? 'Tentar enviar de novo' : 'Entrar no ranking'}</button>`;
}
async function enviarResultado() { const e = E; if (e.enviando) return; e.enviando = 1; try { const r = await NET.pedir('POST', 'resultado', { id: e.pid, semana: e.sem, crimes: e.crimes }); e.fim.pos = r.posicao; e.fim.pontos = r.pontos; e.fim.erro = null; } catch (x) { e.fim.erro = x.message; } e.enviando = 0; salvar(); mostrarRank(); }
document.addEventListener('submit', async ev => { if (ev.target.id !== 'fConta') return; ev.preventDefault(); const f = ev.target, b = $('cOk'), er = $('cErro'); b.disabled = true; er.hidden = true;
  try { const r = await NET.pedir('POST', f.dataset.modo, { apelido: $('cAp').value, senha: $('cSe').value }); NET.eu = r.apelido; if (E && E.fim && E.fim.tipo === 'aprovado' && E.pid && !E.fim.pos && tela === 'fim') { E.fim.erro = null; dlg.close(); mostrarRank(); } else A.ranking(); }
  catch (x) { er.textContent = x.message; er.hidden = false; b.disabled = false; } });

/* ---------- apoio: só depois de alguns minutos jogando de verdade ---------- */
setInterval(() => { if (document.visibilityState === 'visible' && (tela === 'jogo' || tela === 'votacao') && Date.now() - ultimo < 75000) { seg += 5; guarda.por('seg', seg); } }, 5000);
function telaApoio(auto) { folha(`<div class="fx"><h2>${auto ? 'Opa, que bom que você tá gostando!' : 'Apoie o jogo'}</h2>${auto ? '<p>Bastante difícil, né?</p>' : ''}<p>Peço de coração: se você tiver disponibilidade, doe <b>R$ 5</b> ou <b>R$ 10</b> pro projeto. Isso ajuda a manter o jogo vivo e mais consistente pro futuro.</p><div><p class="sub" style="margin-bottom:6px">Chave Pix</p><p class="chave" id="chave">${esc(APOIO.chave)}</p></div><div class="bts"><button class="p" data-a="copiarPix">Copiar chave Pix</button><button data-a="ok">${auto ? 'Agora não, quero jogar' : 'Fechar'}</button></div><p class="sub">A doação é livre e não dá vantagem no jogo.</p></div>`); }
function pedirApoio() { if (seg < APOIO.minutos * 60 || guarda.ler('apoio', 0) || dlg.open || !['jogo', 'fim'].includes(tela)) return; guarda.por('apoio', 1); telaApoio(true); }

/* ---------- início ---------- */
function iniciar(d) { if (d && d.E) atualizar(d.E); if (d && d.E && d.E.v === 4) { E = d.E; if (d.tela === 'jogo' && !E.fim) { aba = d.aba || 'pol'; ir('jogo'); desenhar(); return; } } if (d && d.txt) $('txtProj').value = d.txt; ir(d && d.tela === 'criar' ? 'criar' : 'inicio'); }
const hot = window.claude && window.claude.hot; if (hot && hot.snapshot) hot.snapshot(() => ({ E, tela, aba, txt: $('txtProj').value }));
if (hot && hot.ready) hot.ready(iniciar); else iniciar((hot && hot.data) || {});
window.__jogo = { get E() { return E; }, set seg(v) { seg = v; }, contar };
}
