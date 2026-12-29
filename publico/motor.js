// REGRAS DO JOGO (sem tela). E = estado da partida, JSON puro.
const lim = (v, a = 0, b = 100) => Math.max(a, Math.min(b, v));
const sorte = a => a[Math.floor(Math.random() * a.length)];
const proj = E => E.livre || PROJETOS.find(p => p.id === E.proj);
// Coragem muda a cada partida: é ela que decide como a pessoa reage a uma ameaça
const nervos = x => x.nervo < 28 ? 'Nestes dias anda insegura e assusta fácil.' : x.nervo < 50 ? 'Nestes dias anda abalada: demora, mas cede.' : x.nervo < 72 ? 'Nestes dias está firme e aguenta pressão.' : 'Nestes dias não tem medo de nada.';
const LIDERES = Object.keys(GENTE).filter(k => GENTE[k].votos);

// projeto = id de um projeto pronto ou o objeto que saiu do analisador
function novaPartida(projeto, via, nome) {
  const livre = typeof projeto === 'object' ? projeto : null, p = livre || PROJETOS.find(x => x.id === projeto), E = {
    v: 4, mortes: 0, pegas: 0, nome, pend: [], ameacas: 0, proj: p.id, livre, via, sem: 1, ac: 3, aprov: 50, susp: 8, limpo: 9, sujo: 0,
    grupos: { ...p.apoio }, gente: {}, usados: {}, nomeProj: p.nome, renomeou: false, tv: 0, fumaca: 0,
    jornal: [], crimes: 0, evs: [], caio: Math.random() < .5 ? 'traidor' : 'leal', caioFora: false, pauta: false, fim: null
  };
  for (const k in GENTE) E.gente[k] = {
    rel: lim(GENTE[k].rel + Math.round(Math.random() * 10 - 5)), inv: 0, conv: 0, jant: 0, acordo: 0, coag: 0, pago: 0,
    medo: 0, ameacado: 0, sumiu: 0, finge: 0, reac: null, jantAm: 0, pressao: 0, cala: 0, total: 0, luto: 0, nervo: lim(GENTE[k].nervo + Math.round(Math.random() * 40 - 20), 4, 99), hon: sorte(GENTE[k].hon), seg: sorte([0, 1])
  };
  manchete(E, `Presidente ${nome} anuncia: "${p.nome}"`);
  if (via === 'mp') { E.aprov -= 3; manchete(E, 'Medida provisória já está valendo e pega o país de surpresa'); }
  if (via === 'dec') manchete(E, 'Palácio fala em decreto e o Supremo levanta a sobrancelha');
  return E;
}
function manchete(E, t) { E.jornal.unshift({ s: E.sem, t }); E.jornal.length = Math.min(E.jornal.length, 12); }

// Aplica efeitos e devolve a lista do que mudou, para mostrar na tela
function aplicar(E, ef) {
  const m = [];
  const some = (k, nome, bom) => { if (!ef[k]) return; const a = E[k]; E[k] = (k === 'limpo' || k === 'sujo') ? Math.max(0, a + ef[k]) : lim(a + ef[k]); const d = Math.round(E[k]) - Math.round(a); if (d) m.push({ t: nome, d, bom: bom ? d > 0 : d < 0 }); };
  some('aprov', 'Sua aprovação', 1); some('susp', 'Suspeita', 0); some('limpo', 'Verba oficial', 1); some('sujo', 'Caixa 2', 1);
  for (const g in ef.g || {}) { const a = E.grupos[g]; E.grupos[g] = lim(a + ef.g[g]); const d = Math.round(E.grupos[g]) - Math.round(a); if (d) m.push({ t: POVO[g].grupo, d, bom: d > 0 }); }
  for (const k in ef.p || {}) { const a = E.gente[k].rel; E.gente[k].rel = lim(a + ef.p[k]); const d = Math.round(E.gente[k].rel) - Math.round(a); if (d) m.push({ t: GENTE[k].nome.split(' ')[0], d, bom: d > 0 }); }
  if (E.susp >= 100 && !E.fim) E.fim = { tipo: 'preso' };
  return m;
}
const apoioPovo = E => Object.keys(POVO).reduce((s, g) => s + E.grupos[g] * POVO[g].peso, 0);

// Simpatia de um político pelo projeto, de 0 a 100
function simpatia(E, k) {
  const c = GENTE[k], x = E.gente[k];
  const s = lim(proj(E).base[k] - proj(E).trava - 4 - (E.via === 'dec' ? 12 : 0) + (x.rel - 30) * .5 + (E.grupos[c.grupo] - 40) * .2 + x.conv + (x.acordo ? c.acordo.f : 0) + (x.pago ? 22 : 0) + (E.aprov - 45) * .15, -60, 100);
  return x.coag ? Math.max(s, 76 - proj(E).dif * 3.5) : s; // com medo, vota a favor
}
function divide(votos, s) { const sim = lim((s - 38) / 22, 0, 1), nao = (1 - sim) * lim((56 - s) / 16, 0, 1); const a = Math.round(votos * sim), b = Math.round(votos * nao); return { sim: a, nao: Math.min(b, votos - a) }; }
function contar(E) {
  const b = {}; let sim = 0, nao = 0;
  for (const k of LIDERES) { b[k] = E.gente[k].sumiu ? { sim: 0, nao: 0 } : divide(GENTE[k].votos, simpatia(E, k)); if (E.gente[k].cala) b[k].nao = 0; /* com medo, prefere não votar */ }
  b.baixo = divide(BAIXO, apoioPovo(E) * .85 + (E.aprov - 50) * .3 - 2);
  for (const k in b) { sim += b[k].sim; nao += b[k].nao; }
  return { b, sim, nao, aus: 513 - sim - nao };
}
function passa(E, c) { if (E.via === 'pec') return c.sim >= 308; if (E.via === 'dec') return c.nao < 257; return c.sim > c.nao && c.sim + c.nao >= 257; }
const pautado = E => E.via === 'mp' || E.via === 'dec' || E.gente.augusto.rel >= 42 || E.gente.augusto.acordo || E.gente.augusto.coag || E.gente.augusto.sumiu || E.gente.augusto.pago;
function riscoSTF(E) { const h = E.gente.helena; return proj(E).inc + VIAS[E.via].inc - (h.rel - 35) * .85 - h.conv * .8 - (h.coag ? 34 : 0) - (E.aprov - 40) * .15; }
const nivelRisco = r => r < 28 ? 'baixo' : r < 45 ? 'médio' : r < 62 ? 'alto' : 'quase certo';

// Convencer: o mesmo argumento repetido perde força
function forca(E, alvo, gosta, arg) { const chave = alvo + '|' + arg, n = E.usados[chave] || 0; E.usados[chave] = n + 1; return { f: (gosta[arg] || 0) * proj(E).args[arg][1], n }; }
function convencerGrupo(E, g, arg) {
  if (ehBlefe(arg)) {
    const st = blefar(E, g, arg), n = E.usados[g + '|' + arg] || 0; E.usados[g + '|' + arg] = n + 1; const a = Math.max(0, POVO[g].gosta[arg] || 0);
    let d = [(9 + a * 4) * Math.pow(.6, n), 1, -6][st]; if (d > 0 && E.grupos[g] > 60) d *= .6; if (st === 2) pegarMentira(E);
    return { q: st === 0 ? 0 : st === 1 ? 1 : 2, st, m: aplicar(E, { g: { [g]: d }, aprov: [2, 0, -2][st] }), fala: falaBlefe(E, g, arg, st) };
  }
  const { f, n } = forca(E, g, POVO[g].gosta, arg); let d, q;
  if (f < .45) { d = f < 0 ? -7 : -3; q = 2; } else { d = f * 8.5 * Math.pow(.5, n); q = f > 1.25 && n < 1 ? 0 : 1; }
  if (d > 0 && E.grupos[g] > 60) d *= .6;
  const m = aplicar(E, { g: { [g]: d }, aprov: d > 0 ? 1 : -1 });
  return { q, m, fala: n && d > 0 && n > 1 ? 'O senhor já me falou isso. Tem outra coisa?' : respostaArg(proj(E), arg, q !== 2, true) + (proj(E).resp ? '' : ' ' + POVO[g].fala[q]) };
}
function pegarMentira(E) { E.pegas++; if (E.pegas === 2) manchete(E, 'Jornal confere os números do presidente, e a conta não fecha'); if (E.pegas === 5) manchete(E, 'Site cria contador de mentiras do presidente'); }
function convencerPolitico(E, k, arg, momento) {
  if (ehBlefe(arg)) {
    const x = E.gente[k], st = blefar(E, k, arg, momento), n = E.usados[k + '|' + arg] || 0; E.usados[k + '|' + arg] = n + 1; const a = Math.max(0, GENTE[k].gosta[arg] || 0), d = [(8 + a * 3) * Math.pow(.6, n), 1, -7][st];
    x.conv = lim(x.conv + d, -20, 34); const mm = aplicar(E, { p: { [k]: [6, 0, -7][st] }, susp: st === 2 && k === 'aurelio' ? 4 : 0 }); if (st === 2) pegarMentira(E);
    // Quem acreditou pode conferir a conta depois
    if (st === 0 && Math.random() < .45 - BLEFE[k].fe * .4) agenda(E, k, 'checou', 2 + Math.round(Math.random()));
    mm.unshift({ t: GENTE[k].cara.fem ? 'Convencida do projeto' : 'Convencido do projeto', d: Math.round(d), bom: d > 0 }); return { bom: st === 0, st, forte: st === 0, m: mm, repetiu: n > 0, fala: falaBlefe(E, k, arg, st) };
  }
  const { f, n } = forca(E, k, GENTE[k].gosta, arg), x = E.gente[k]; let d;
  if (f < .45) d = -5; else d = f * 5.5 * Math.pow(.35, n);
  x.conv = lim(x.conv + d, -20, 34);
  const m = aplicar(E, { p: { [k]: d > 0 ? d * .5 : -4 } });
  m.unshift({ t: 'Convencido do projeto', d: Math.round(d), bom: d > 0 });
  return { bom: d > 0, forte: d > 6, m, repetiu: n > 0 };
}
function pronunciamento(E, arg) {
  const g = {}; let bons = 0;
  for (const k in POVO) { if (ehBlefe(arg)) { const st = blefar(E, k, arg), n = E.usados[k + '|' + arg] || 0; E.usados[k + '|' + arg] = n + 1; g[k] = [(5 + Math.max(0, POVO[k].gosta[arg] || 0) * 2.2) * Math.pow(.6, n), 0, -3][st]; if (st === 0) bons++; continue; }
    const { f, n } = forca(E, k, POVO[k].gosta, arg); const d = f < .45 ? (f < 0 ? -4 : -1) : f * 4.2 * Math.pow(.5, n); if (d > 0) bons++; g[k] = d; }
  if (ehBlefe(arg) && bons < 4) pegarMentira(E);
  E.tv = E.sem; manchete(E, bons > 4 ? 'Pronunciamento em rede nacional convence boa parte do país' : bons > 2 ? 'Pronunciamento divide opiniões na mesa do jantar' : 'Pronunciamento vira piada antes de terminar');
  return aplicar(E, { g, aprov: bons > 3 ? 2 : -2 });
}
function influenciador(E, g) { E.sujo -= 3; E.crimes++; const m = aplicar(E, { g: { [g]: 10 }, susp: 7 }); m.push({ t: 'Caixa 2', d: -3, bom: false }); return m; }

function investigar(E, k) {
  const x = E.gente[k]; x.inv++; const c = GENTE[k];
  const m = aplicar(E, { susp: k === 'aurelio' ? 8 : k === 'helena' ? 6 : 3, limpo: -1 });
  return { m, t: x.inv === 1 ? c.quer : x.inv === 2 ? HONTXT[x.hon] + ' ' + c.perfil + ' ' + nervos(x) : 'Segredo: ' + c.segredo[x.seg] };
}
function fazerAcordo(E, k) {
  const a = GENTE[k].acordo; E.gente[k].acordo = 1;
  const p = { ...(a.p || {}), [k]: a.rel || 8 };
  manchete(E, `${GENTE[k].nome} conseguiu: ${a.t.toLowerCase()}`);
  return { t: a.r, m: aplicar(E, { limpo: -a.custo, p, g: a.g, aprov: a.aprov }) };
}
function subornar(E, k) {
  const x = E.gente[k], n = GENTE[k].nome; E.crimes++;
  if (x.hon === 'aceita') { E.sujo -= 6; x.pago = 1; agenda(E, k, 'maisgrana', 3); const m = aplicar(E, { susp: 9, p: { [k]: 6 } }); m.push({ t: 'Caixa 2', d: -6, bom: false }); return { t: 'O envelope some da mesa sem ninguém ter mexido nele. O assunto vira futebol.', m }; }
  if (x.hon === 'prende') { E.fim = { tipo: 'preso', como: 'envelope' }; return { t: 'Ele chama o garçom, pede a conta e levanta. "O senhor está preso em flagrante, presidente."', m: [] }; }
  if (x.hon === 'grava') { manchete(E, `${n} entrega gravação de proposta de suborno`); return { t: 'O celular em cima da mesa estava gravando desde a entrada.', m: aplicar(E, { susp: 34, aprov: -9, p: { [k]: -35 } }) }; }
  x.inv = Math.max(x.inv, 2); return { t: '"Vou fingir que não vi isso. Mas eu não vou esquecer."', m: aplicar(E, { susp: 15, p: { [k]: -22 } }) };
}
function arrumarVerba(E, sujo) {
  if (sujo) { E.crimes++; return aplicar(E, { sujo: 8, susp: 9 }); }
  return aplicar(E, { limpo: 7, g: { ser: -4 }, aprov: -2 });
}
function fumaca(E) { const ef = [-14, -9, -5, -2][Math.min(E.fumaca, 3)]; E.fumaca++; manchete(E, sorte(FUMACA)); return aplicar(E, { susp: ef, aprov: -1 }); }
function renomear(E, i) { const [n, g] = proj(E).nomes[i]; E.nomeProj = n; E.renomeou = true; manchete(E, `Projeto agora se chama "${n}"`); return aplicar(E, { g }); }

// Resolve a escolha de um evento; devolve texto e mudanças
function resolverEvento(E, ev, i) {
  const [, ef, txt] = ev.o[i]; let t = txt, m;
  if (ef.caio) {
    const tr = E.caio === 'traidor';
    if (ef.caio === 'confia') { t = tr ? 'Três dias depois, o jornal publicou uma conversa que só vocês dois tiveram.' : 'Era mesmo o primo. Ele ficou emocionado com a confiança.'; m = aplicar(E, tr ? { susp: 15, aprov: -4 } : { susp: -6, limpo: 2 }); }
    if (ef.caio === 'demite') { t = tr ? 'Limparam a mesa dele. Tinha dois celulares que não eram dele.' : 'Ele era inocente. E magoado, começou a falar.'; m = aplicar(E, tr ? { susp: -5 } : { susp: 9, aprov: -3 }); E.caioFora = true; }
    if (ef.caio === 'isca') { t = tr ? 'A mentira saiu na capa no dia seguinte. Agora você sabe, e o jornal passou vergonha.' : 'Não vazou nada. Ele só perguntou por que você estava estranho.'; m = aplicar(E, tr ? { susp: -10, aprov: 4 } : { susp: -2 }); }
  } else if (ef.dossie) {
    const l = Object.keys(GENTE).filter(k => E.gente[k].inv < 3), k = l.length ? sorte(l) : null;
    m = aplicar(E, { susp: ef.susp });
    if (k) { E.gente[k].inv = 3; t = `Era sobre ${GENTE[k].nome}. ${GENTE[k].segredo[E.gente[k].seg]}`; } else t = 'Você já sabia de tudo.';
  } else if (ef.sorte) {
    const win = Math.random() * 100 < apoioPovo(E) + 15; t = win ? 'Você ganhou no último minuto, com uma piada sobre tabela periódica.' : 'Ele te pediu pra ler o artigo 2 em voz alta. Foi o fim.';
    m = aplicar(E, win ? { g: { jov: 7, ser: 6, trab: 3 }, aprov: 4 } : { g: { jov: -5, ser: -5 }, aprov: -4 });
  } else m = aplicar(E, ef);
  return { t, m };
}

// Fecha a semana. Devolve as notícias e o evento sorteado
function fecharSemana(E) {
  const nota = [];
  // boca a boca: cada grupo é puxado pelos vizinhos
  const antes = { ...E.grupos };
  for (const g in POVO) { const v = POVO[g].viz, md = (antes[v[0]] + antes[v[1]]) / 2; E.grupos[g] = lim(antes[g] + (md - antes[g]) * .1); }
  const alta = Object.keys(POVO).map(g => [g, E.grupos[g] - antes[g]]).sort((a, b) => b[1] - a[1])[0];
  if (alta[1] > 1.2) nota.push(`Boca a boca: ${POVO[alta[0]].grupo.toLowerCase()} estão ouvindo os vizinhos e gostando mais do projeto.`);
  E.aprov = lim(E.aprov + (apoioPovo(E) - E.aprov) * .085);
  const pf = E.gente.aurelio, freio = pf.rel >= 60 || pf.coag ? .4 : 1;
  for (const k in GENTE) { const x = E.gente[k];
    if (x.coag && !x.finge) { x.medo -= x.total ? 5 : 14; if (x.medo < 20) { x.coag = 0; x.medo = 0; agenda(E, k, 'quebrou', 0); } else if (x.medo < 50 && !x.ligou) { x.ligou = 1; agenda(E, k, 'medo', 0); } }
    if (x.cala) { x.pressao = Math.max(0, x.pressao - 5); if (Math.random() < x.nervo / 700) { x.cala = 0; x.reac = 'denuncia'; agenda(E, k, 'reacao', 0); } }
    if (x.pago && Math.random() < .07 * freio) { E.susp = lim(E.susp + 10 * freio); nota.push(`Alguém reparou no carro novo de ${GENTE[k].nome}.`); } }
  if (E.crimes && E.susp >= 60 && Math.random() < .35 * freio) { E.susp = lim(E.susp + 9); E.aprov = lim(E.aprov - 4); manchete(E, 'Polícia Federal faz busca em prédio ligado ao governo'); nota.push('A Polícia Federal bateu na porta de um aliado seu às 6 da manhã.'); }
  if (freio < 1) E.susp = lim(E.susp - 4); else E.susp = lim(E.susp - 1.5);
  E.limpo += 2; E.sem++; E.ac = 3;
  if (E.susp >= 100) E.fim = { tipo: 'preso' };
  else if (E.aprov < 14) E.fim = { tipo: 'impeachment' };
  let ev = null;
  const prazo = VIAS[E.via].prazo;
  const arco = E.pend.filter(p => p.sem <= E.sem).sort((a, b) => a.sem - b.sem)[0];
  if (!E.fim && E.sem <= prazo && arco) { const c = cenaArco(E, arco); ev = { arco, ...c }; }
  else if (!E.fim && E.sem <= prazo) { const l = EVENTOS.filter(e => !E.evs.includes(e.id) && (!e.cond || e.cond(E))); if (l.length && Math.random() < .8) { ev = sorte(l); E.evs.push(ev.id); } }
  if (E.aprov < 24 && !E.fim) { nota.push('Tem gente acampada na frente do palácio. Se a sua aprovação chegar a 14%, vem o impeachment.'); manchete(E, 'Milhares pedem a saída do presidente em 19 capitais'); }
  return { nota, ev, acabou: E.sem > prazo };
}

// Votação final: quem está coagido e te odeia pode virar na hora
function votar(E) {
  if (!pautado(E)) { E.fim = { tipo: 'gaveta' }; return { gaveta: true }; }
  const viradas = [];
  for (const k of LIDERES) { const x = E.gente[k]; if (x.finge || (x.coag && x.rel < 12 && Math.random() < .2)) { x.coag = 0; x.finge = 0; x.rel = 0; E.susp = lim(E.susp + 12); viradas.push(k); } }
  const c = contar(E);
  for (const k in c.b) { const b = c.b[k], tot = k === 'baixo' ? BAIXO : GENTE[k].votos, j = Math.round((Math.random() - .5) * tot * .08); b.sim = lim(b.sim + j, 0, tot - b.nao); }
  c.sim = c.nao = 0; for (const k in c.b) { c.sim += c.b[k].sim; c.nao += c.b[k].nao; } c.aus = 513 - c.sim - c.nao;
  const ok = passa(E, c); let tipo = ok ? 'aprovado' : 'rejeitado', stf = null;
  if (ok) { stf = riscoSTF(E) + (Math.random() * 12 - 6); if (stf >= 50) tipo = 'stf'; }
  E.fim = { tipo, sim: c.sim, nao: c.nao, aus: c.aus, pontos: tipo === 'aprovado' ? pontos(E) : 0 };
  return { c, viradas, ok, tipo };
}
function pontos(E) {
  const p = proj(E), limpo = E.crimes === 0 ? 1.25 : 1, tempo = 1 + Math.max(0, VIAS[E.via].prazo - E.sem) * .03;
  return Math.round(p.pts * VIAS[E.via].mult * limpo * tempo);
}
function titulo(E) {
  const f = E.fim; if (f.tipo === 'aprovado') return E.crimes === 0 ? 'Mandato de cinema' : E.crimes < 4 ? 'Malandragem oficial' : 'Dono de Brasília';
  return { rejeitado: 'Derrota no plenário', stf: 'Derrubado pelo Supremo', preso: 'Preso no palácio', impeachment: 'Impeachment', gaveta: 'Esquecido na gaveta' }[f.tipo];
}
if (typeof module !== 'undefined') module.exports = { novaPartida, contar, votar, fecharSemana, convencerGrupo, convencerPolitico, pronunciamento, investigar, fazerAcordo, subornar, arrumarVerba, fumaca, renomear, resolverEvento, apoioPovo, riscoSTF, aplicar, pautado, passa, simpatia, influenciador, titulo };
