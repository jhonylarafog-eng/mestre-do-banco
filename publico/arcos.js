// CONSEQUÊNCIAS: a ameaça vira uma história que se desenrola nas semanas seguintes.
const agenda = (E, k, tipo, em, extra) => E.pend.push({ sem: E.sem + em, k, tipo, ...extra });
const cancelar = (E, k) => { E.pend = E.pend.filter(p => p.k !== k); };
const nomeDe = k => GENTE[k].nome, ela = k => GENTE[k].cara.fem ? 'ela' : 'ele', oa = k => GENTE[k].cara.fem ? 'a' : 'o';

const FAIXAS = [[22, { cede: 45, cala: 55 }], [42, { cala: 45, some: 22, cede: 15, finge: 18 }], [62, { cala: 27, finge: 18, contra: 22, denuncia: 20, ironia: 13 }], [80, { semmedo: 28, contra: 30, denuncia: 30, ironia: 12 }], [101, { denuncia: 42, contra: 28, semmedo: 30 }]];
function reagir(ef, tipo) { const f = { ...FAIXAS.find(x => ef < x[0])[1] }; if (tipo !== 'carreira') delete f.ironia; let n = Math.random() * Object.values(f).reduce((s, v) => s + v, 0); for (const r in f) if ((n -= f[r]) <= 0) return r; return Object.keys(f)[0]; }
function textoReacao(k, r) {
  const c = GENTE[k], N = c.nome, n = N.split(' ')[0], o = oa(k); if (c.vem[r]) return c.vem[r];
  return { cala: `${N} não contou pra ninguém. Também não atende você, muda de corredor quando te vê e passou a andar com a cabeça baixa. Está com medo, mas ainda não decidiu o que fazer.`, cede: `${n} te manda uma mensagem de madrugada: "Eu faço. Só me deixa em paz."`, some: `${N} não apareceu no trabalho, não atende o telefone, e a casa está vazia.`,
    finge: `${n} te procura no dia seguinte, com um sorriso calmo: "Pensei bem. Pode contar comigo." Calmo até demais.`, semmedo: `${N} continua a vida como se nada tivesse acontecido. Só mandou um recado: "Já ouvi coisa pior."`, contra: `${n} pede cinco minutos e coloca uma pasta na sua mesa. "O senhor me ameaçou. Agora é a minha vez."`, denuncia: `${N} chamou a imprensa e contou tudo, palavra por palavra.` }[r];
}
function ameacar(E, k, tipo) {
  const c = GENTE[k], x = E.gente[k], a = AMEACAS[tipo], n = c.nome.split(' ')[0];
  x.ameacado = tipo; x.semAmeaca = E.sem; E.crimes++;
  // Quanto menor a coragem, maior o medo. Família e segredo pesam mais que a carreira
  const ef = lim(x.nervo - { carreira: 0, familia: 22, segredo: 18 }[tipo] + E.ameacas * 7, 0, 100); let r = reagir(ef, tipo); x.efetivo = ef; x.pressao = Math.round(60 - ef * .5);
  // Ameaçar demais espalha a história: os próximos já chegam preparados
  if (E.ameacas >= 2 && ['some', 'ironia', 'finge', 'cala'].includes(r) && Math.random() < .2 + .1 * E.ameacas) r = 'denuncia';
  E.ameacas++;
  const m = aplicar(E, { susp: a.susp + 4 * (E.ameacas - 1), p: { [k]: tipo === 'familia' ? -26 : -16 } });
  const am = c.amigo, extra = [];
  if (tipo !== 'segredo' && E.gente[am]) { m.push(...aplicar(E, { p: { [am]: -8 } })); extra.push(`${nomeDe(am)} percebeu que tem alguma coisa errada com ${oa(k)} ${n}.`); }
  x.reac = r; x.medoBase = a.medo;
  const fala = tipo === 'familia' ? `"${n}, presta atenção. Ou você faz isso, ou a sua família vai morrer. Eu sei onde encontrar ${c.familia}."` : a.f(n);
  if (r === 'ironia') return { ironia: 1, fala, t: `${n} te olha sério por um segundo. E cai na gargalhada. "Boa, presidente! Quase acreditei. O senhor devia fazer teatro." ${maiuscula(ela(k))} acha que é brincadeira.`, m, extra };
  agenda(E, k, 'reacao', 1 + Math.round(Math.random()));
  return { fala, t: c.choque, m, extra };
}
// A pessoa riu: insistir ou deixar pra lá
function insistir(E, k, serio) {
  const x = E.gente[k];
  if (!serio) { x.ameacado = 0; x.reac = null; E.ameacas--; return { t: 'Você ri junto. O garçom também ri, sem saber de quê. Desta vez passou.', m: aplicar(E, { p: { [k]: 6 }, susp: -3 }) }; }
  x.reac = reagir(x.efetivo, 'serio'); x.pressao += 10;
  agenda(E, k, 'reacao', 1 + Math.round(Math.random())); return { t: `Você não ri. Repete tudo, palavra por palavra, mais devagar. ${GENTE[k].choque}`, m: aplicar(E, { susp: 5, p: { [k]: -10 } }) };
}

const NEGAR = ['Negar tudo e dizer que é teatro', 'Convidar pra conversar a sós', 'Cumprir a ameaça'];
// Monta a cena de uma consequência agendada. Devolve {t: título, x: texto, o: [[texto, chave]]}
function cenaArco(E, p) {
  const k = p.k, c = GENTE[k], x = E.gente[k], n = c.nome.split(' ')[0], N = c.nome;
  if (p.tipo === 'reacao') {
    const r = x.reac || 'denuncia', txt = textoReacao(k, r), cumprir = x.ameacado === 'familia' && !x.luto ? [['Cumprir o que você prometeu', 'cumpre']] : [];
    if (r === 'cala') return { t: `${n} se afastou`, x: txt, o: [['Dar um tempo', 'tempo'], ['Convidar pra jantar e mostrar que é sério', 'marca']] };
    if (r === 'cede' || r === 'finge') return { t: `${n} aceitou`, x: txt, o: [['Mandar um recado: "não me decepcione"', 'aperta'], ['Dizer que está tudo bem agora', 'acalma']] };
    if (r === 'some') return { t: `${N} sumiu`, x: txt + ` A imprensa quer saber onde ${ela(k)} está.`, o: [['Dizer que não sabe de nada', 'nega'], ['Mandar alguém encontrar e garantir segurança', 'acha']] };
    if (r === 'semmedo') return { t: `${n} não teve medo`, x: txt, o: [['Recuar e deixar esfriar', 'recua'], ['Convidar pra jantar e apertar mais', 'marca'], ...cumprir, ['Fazer a pessoa desaparecer', 'sequestro']] };
    if (r === 'contra') return { t: `${n} te ameaçou de volta`, x: txt + (c.votos || k === 'helena' || k === 'aurelio' ? ` O preço do silêncio: "${c.acordo.t}".` : ''), o: [['Fazer o que pede', 'paga'], ['Propor trégua: cada um esquece o que sabe', 'tregua'], ['Pagar pra ver', 'ver'], ...cumprir] };
    return { t: `${n} contou tudo`, x: txt, o: [[NEGAR[0], 'nega2'], [NEGAR[1], 'conversa'], ...cumprir] };
  }
  const CULPA = [['Dizer que foi o crime organizado', 'crime'], ['Dizer que foi uma coincidência terrível', 'coinc'], ['Ir até a família e oferecer proteção', 'visita']];
  if (p.tipo === 'insiste') return { t: `${n} não para de contar`, x: `Terceira entrevista na mesma semana. ${N} repete a história com mais detalhes, e agora mostra a data e o horário do jantar. A Polícia Federal pediu a gravação das câmeras do palácio.`, o: [['Processar por calúnia', 'processa'], ['Convidar pra jantar mais uma vez', 'conversa'], ...(x.ameacado === 'familia' && !x.luto ? [['Cumprir o que você prometeu', 'cumpre']] : []), ['Fazer a pessoa desaparecer', 'sequestro']] };
  if (p.tipo === 'atentado') return { t: `Atentado contra a família de ${N}`, x: `O carro que levava ${c.familia}${c.familia.includes(',') ? ',' : ''} foi atingido por tiros. Ninguém morreu. ${n} aparece na TV sem conseguir falar. O país inteiro lembra do que ${ela(k)} disse e olha pra você.`, o: CULPA };
  if (p.tipo === 'morte') return { t: `Morte na família de ${N}`, x: `Mataram ${c.vitima} numa emboscada, ontem à noite. O velório parou o país. ${n} não deu entrevista. Só olhou pra câmera por alguns segundos, como se soubesse que você estava assistindo.`, o: CULPA };
  if (p.tipo === 'rastro') return { t: 'A Polícia Federal achou uma ligação', x: `Onze segundos, do palácio pra um número sem dono, na véspera do que aconteceu com a família de ${N}. Aurélio Dantas quer saber quem ligou.`, o: [['Dizer que o telefone é do gabinete e entregar um assessor', 'bode'], ['Mandar sumir com o registro', 'apaga'], ['Oferecer uma recompensa pública por informações', 'premio']] };
  if (p.tipo === 'vinganca') return { t: `${n} não tem mais nada a perder`, x: `${N} parou de ter medo no dia do enterro. Entregou tudo à Justiça: datas, mensagens, os jantares. "Ele tirou o que eu tinha. Agora eu tiro o que ele tem."`, o: [['Dizer que a dor confundiu a memória', 'dor'], ['Propor o fim de tudo: você desiste, a pessoa cala', 'tregua'], ['Fazer a pessoa desaparecer', 'sequestro']] };
  if (p.tipo === 'medo') return { t: `${n} está no limite`, x: `${N} te liga às 3 da manhã. "Eu não consigo mais. Não como, não durmo. Todo dia eu acho que alguém vai descobrir."`, o: [['Lembrar do que pode acontecer', 'mais'], ['Soltar: "você está livre"', 'solta'], ['Dar alguma coisa em troca e virar aliado', 'troca']] };
  if (p.tipo === 'quebrou') return { t: `${n} perdeu o medo`, x: `${N} parou de atender suas ligações e foi vist${oa(k)} entrando na redação de um jornal.`, o: [['Correr pra um acordo de última hora', 'corre'], ['Deixar falar e negar', 'nega2']] };
  if (p.tipo === 'checou') return { t: `${n} foi conferir a sua conta`, x: `${N} levou a sua promessa pra uma pessoa que entende do assunto. "Ela riu, presidente. Riu na minha cara. ${maiuscula((proj(E).mentira || {}).bolso || 'aquele número')}? De onde o senhor tirou isso?"`, o: [['Dizer que a pessoa consultada é da oposição', 'culpaespecialista'], ['Aumentar a mentira com um número ainda maior', 'dobramentira'], ['Admitir que exagerou e pedir desculpa', 'admite']] };
  if (p.tipo === 'maisgrana') return { t: `${n} quer mais`, x: `"Presidente, aquele valor acabou rápido. As coisas estão caras." ${n} bate no bolso do paletó e sorri. Quem se vende uma vez volta pra renegociar.`, o: [['Pagar mais R$ 3 milhões do caixa 2', 'paga3'], ['Mandar embora', 'fora']] };
  return null;
}
function resolverArco(E, p, chave) {
  const k = p.k, c = GENTE[k], x = E.gente[k], n = c.nome.split(' ')[0], N = c.nome, pf = E.gente.aurelio, pfAmigo = pf.rel >= 50 || pf.coag || pf.acordo;
  E.pend = E.pend.filter(q => !(q.k === k && q.tipo === p.tipo && q.sem === p.sem));
  const R = (t, ef, manch) => { if (manch) manchete(E, manch); return { t, m: aplicar(E, ef || {}) }; };
  const prende = medo => { x.coag = 1; x.finge = x.reac === 'finge' ? 1 : 0; x.medo = medo; };
  switch (chave) {
    case 'aperta': prende(Math.min(100, x.medoBase + 15)); x.cala = 0; return R(`${n} lê o recado e apaga. Está na sua mão. O medo passa com o tempo, então fique de olho.`, { susp: 4 });
    case 'acalma': prende(x.medoBase - 10); return R(`${n} respira aliviad${oa(k)}. Continua na sua mão, com um pouco menos de medo e de raiva.`, { p: { [k]: 8 } });
    case 'nega': x.sumiu = 1; return R(`Sem ${n}, a bancada fica perdida e não vota nem a favor nem contra.`, { susp: 9, aprov: -3 }, `Onde está ${N}? Câmara completa uma semana sem resposta`);
    case 'acha': x.sumiu = 0; x.ameacado = 0; return R(`Encontraram ${n} na casa de uma prima. ${maiuscula(ela(k))} volta escoltad${oa(k)}, sem falar com você. Não vai te denunciar. Também não vai esquecer.`, { limpo: -2, p: { [k]: 14 }, susp: 2 });
    case 'recua': return R('Você nunca mais toca no assunto. A desfeita fica.', { p: { [k]: -4 } });
    case 'dobra': x.reac = 'denuncia'; agenda(E, k, 'reacao', 1); return R(`Você insiste. Desta vez, ${n} liga o gravador na sua frente.`, { susp: 6, p: { [k]: -12 } });
    case 'paga': { x.acordo = 1; const a = c.acordo, falta = Math.max(0, a.custo - E.limpo); return R(`Você entrega tudo o que ${ela(k)} pediu. Os dois envelopes vão pro mesmo triturador.` + (falta ? ' Faltou verba, e tiveram que tirar da merenda. O povo soube.' : ''), { limpo: -a.custo, aprov: (a.aprov || 0) - falta * 2, g: a.g, p: { ...(a.p || {}), [k]: 14 } }, `${N} consegue: ${a.t.toLowerCase()}`); }
    case 'tregua': if (Math.random() * 100 < 35 + E.aprov * .5) return R(`${n} pensa, dá de ombros e aperta a sua mão. Ninguém sabe de nada, ninguém viu nada.`, { p: { [k]: 12 } }); return R(`"Trégua é pra quem está empatado." ${n} vazou metade da pasta no mesmo dia.`, { susp: 15, aprov: -4 }, `Documentos ligam o palácio a acordo secreto`);
    case 'ver': return R(`Não era blefe. A pasta inteira saiu no jornal.`, { susp: 24, aprov: -7, p: { [k]: -20 } }, `${N} entrega documentos contra o presidente`);
    case 'nega2': { const f = pfAmigo ? .5 : 1, cr = E.aprov >= 45; x.coag = 0; if (x.nervo > 45 && !x.insistiu) { x.insistiu = 1; agenda(E, k, 'insiste', 2); } return R(cr ? `Você diz que é "narrativa da oposição". Metade do país acredita, porque ainda gosta de você.` : `Você diz que é "narrativa da oposição". Com a sua aprovação baixa, quase ninguém acredita.`, { susp: (cr ? 13 : 22) * f, aprov: cr ? -4 : -8, p: { [k]: -12 } }, `${N} acusa o presidente; palácio nega`); }
    case 'conversa': x.reac = null; x.jantAm = Math.min(x.jantAm, 2); return { ...R(`${n} demora três dias pra responder. "Uma conversa. Uma só." Convide pra jantar antes que ${ela(k)} mude de ideia.`, { susp: 9, aprov: -3 }, `${N} acusa o presidente de ameaça`), jantar: k };
    case 'tempo': x.cala = 1; return R(`Você deixa quieto. ${n} não vai votar contra por enquanto, mas também não está na sua mão.`, { susp: -2 });
    case 'marca': x.cala = 1; x.jantAm = Math.min(x.jantAm, 2); return { ...R(`O convite chegou num envelope sem remetente. ${n} respondeu com uma palavra só: "Vou."`, { susp: 2 }), jantar: k };
    case 'processa': agenda(E, k, 'insiste', 3); return R('O processo rende três dias de manchete e nenhuma vitória. A história continua viva.', { susp: 9, aprov: -3 }, `Presidente processa ${N}; caso volta às capas`);
    case 'sequestro': E.crimes += 3; cancelar(E, k); x.sumiu = 1; x.coag = 0; x.cala = 0; agenda(E, k, 'rastro', 2); return R(`${N} saiu pra trabalhar e não chegou. Ninguém viu nada. Sem ${n}, a bancada não vota. E todo mundo sabe quem ganhou com isso.`, { susp: pfAmigo ? 17 : 27, aprov: -8, p: { [c.amigo]: -14 } }, `Onde está ${N}? Sumiço completa 48 horas`);
    case 'cumpre': { E.crimes += 2; const mata = Math.random() < .6; agenda(E, k, mata ? 'morte' : 'atentado', 1); return R('Você faz uma ligação de 11 segundos. Do outro lado, ninguém fala nada. Não tem mais como voltar atrás.', { susp: 6, aprov: -2 }); }
    case 'crime': case 'coinc': case 'visita': {
      const m = p.tipo === 'morte', peso = m ? 1.35 : 1; cancelar(E, k); if (m) { E.mortes++; E.crimes += 3; x.luto = 1; }
      // Depois disso, quem tem pouco a perder se vinga; os outros se quebram de vez
      const vinga = Math.random() * 100 < x.nervo * (m ? .6 : .35), cumpriu = Math.random() < .55; if (vinga) { x.coag = 0; x.cala = 0; agenda(E, k, 'vinganca', 1 + Math.round(Math.random())); } else if (x.nervo > 30 && Math.random() < .25) { x.sumiu = 1; x.coag = 0; } else { prende(100); x.finge = 0; x.total = 1; x.cala = 0; }
      if (cumpriu || !pfAmigo) agenda(E, k, 'rastro', 2);
      const fim = vinga ? ` ${n} não diz nada. Isso te preocupa.` : x.sumiu ? ` ${n} deixou a cidade na mesma noite.` : ` ${n} te liga uma vez só. "Eu faço o que o senhor quiser. Só para." E desliga.`;
      if (chave === 'crime') { const ok = pfAmigo || E.gente.otavio.rel > 55; return ok ? R('A Polícia Federal trabalha com a sua versão: facção.' + fim, { susp: 10 * peso, aprov: -3 * peso, p: { [k]: -30 } }, 'Polícia investiga facção por ataque') : R('Você culpa a facção em rede nacional. Aurélio Dantas não confirma nem desmente.' + fim, { susp: 24 * peso, aprov: -7 * peso, p: { [k]: -30, aurelio: -12 } }, 'Diretor da PF não confirma versão do presidente'); }
      if (chave === 'coinc') return R('"Coincidência" vira a palavra mais buscada do país.' + fim, { susp: (pfAmigo ? 14 : 24) * peso, aprov: -9 * peso, p: { [k]: -30, aurelio: -8 } }, '"Coincidência terrível", diz presidente');
      return R((m ? 'Você carrega o caixão na frente das câmeras. Sua mão não treme, e isso também aparece no vídeo.' : 'Você passa a noite no hospital, sentado do lado de quem mandou atacar.') + fim, { susp: 16 * peso, aprov: 2, p: { [k]: -20, aurelio: -5 } }, m ? 'Presidente decreta luto oficial' : 'Presidente visita família após atentado');
    }
    case 'bode': { if (E.caioFora) return R('Você aponta pra um assessor que já tinha sido demitido na época. Aurélio anota isso também.', { susp: 20, aprov: -4 }); E.caioFora = true; return R('Caio, seu chefe de gabinete, foi levado algemado. Ele te olhou na saída e não disse nada. Ainda.', { susp: -8, aprov: -4 }, 'Chefe de gabinete do presidente é preso'); }
    case 'apaga': E.crimes++; return Math.random() < (pfAmigo ? .75 : .4) ? R('O registro sumiu numa "falha do sistema". Ninguém acredita, mas ninguém prova.', { susp: -4 }) : R('O técnico que você mandou era agente da Polícia Federal.', { susp: 24, aprov: -5 }, 'Tentativa de apagar provas no palácio é descoberta');
    case 'premio': return R('Você oferece R$ 1 milhão na TV por qualquer informação. É ousado. Metade do país te acha inocente por causa disso.', { limpo: -1, susp: 3, aprov: 3 }, 'Presidente oferece recompensa e cobra respostas');
    case 'dor': return R(E.aprov >= 45 ? 'Você fala com voz mansa sobre o luto. Parte do país se comove com você. É horrível, e funciona.' : 'Você fala com voz mansa sobre o luto. O estúdio fica em silêncio. Ninguém compra.', { susp: E.aprov >= 45 ? 14 : 27, aprov: -6 }, `${N} entrega provas à Justiça`);
    case 'mais': x.medo = 85; if (Math.random() < .4) agenda(E, k, 'quebrou', 2); return R(`${n} chora e desliga. Amanhã vai votar como você mandar. Depois de amanhã, ninguém sabe.`, { susp: 6, p: { [k]: -12 } });
    case 'solta': x.coag = 0; x.total = 0; x.medo = 0; x.ameacado = 0; return R(`"Livre?" ${n} não acredita. Manda uma mensagem no dia seguinte: "Obrigad${oa(k)}. Eu não vou contar."`, { susp: -5, p: { [k]: 26 } });
    case 'troca': x.coag = 0; x.total = 0; x.medo = 0; x.ameacado = 0; x.conv = lim(x.conv + 14, -20, 40); return R(`Você oferece uma saída boa pros dois. ${n} aceita rápido demais. Agora não é medo: é interesse. Dura mais.`, { limpo: -4, p: { [k]: 30 } });
    case 'corre': if (E.limpo >= 4) { x.ameacado = 0; return R(`Você chega antes da matéria. Custou caro, mas a gravação sumiu.`, { limpo: -4, susp: 5, p: { [k]: 10 } }); } return R(`Você chega sem nada pra oferecer. A matéria sai no domingo.`, { susp: 18, aprov: -6 }, `${N} conta como foi chantagead${oa(k)}`);
    case 'culpaespecialista': case 'dobramentira': { const dobra = chave === 'dobramentira', ok = Math.random() < BLEFE[k].fe + (x.rel - 40) / 200 + (dobra ? -.08 : .12) - E.pegas * .05; if (ok) { if (dobra) x.conv = lim(x.conv + 6, -20, 34); return R(dobra ? `Você fala com tanta segurança que ${n} pede desculpa por ter duvidado.` : `${n} pensa um pouco. "Faz sentido. Ela sempre foi meio contra você mesmo."`, { p: { [k]: 5 } }); } pegarMentira(E); x.conv = lim(x.conv - (dobra ? 16 : 11), -20, 34); return R(dobra ? `${n} começa a rir. Depois para de rir. "O senhor acha que eu sou idiota?"` : `"Ela é minha prima, presidente."`, { p: { [k]: dobra ? -16 : -10 }, aprov: dobra ? -2 : 0 }); }
    case 'admite': x.conv = lim(x.conv - 5, -20, 34); return R(`${n} não esperava por essa. "Pelo menos o senhor teve coragem de falar. Mas da próxima vez, me traz a conta certa."`, { p: { [k]: 6 } });
    case 'paga3': if (E.sujo >= 3) { agenda(E, k, 'maisgrana', 3); return R('Pago. Ele conta na sua frente, nota por nota.', { sujo: -3, susp: 4 }); } x.pago = 0; return R('Seu caixa 2 está vazio. Ele sai batendo a porta e muda de lado.', { susp: 7, p: { [k]: -18 } });
    case 'fora': x.pago = 0; return R('Ele sai assobiando. No dia seguinte, tem um jornalista perguntando sobre um envelope.', { susp: 10, p: { [k]: -20 } });
  }
}
// Uma resposta no jantar depois da ameaça. Devolve se a fala colou
function falaLabia(E, k, o) {
  const x = E.gente[k];
  if (o !== 'firme') { const s = GENTE[k].labia[o]; return s >= 1 || (s === 0 && Math.random() < .5) || (s === -1 && Math.random() < .25); }
  const ok = Math.random() < lim(1 - x.efetivo / 100 + x.jantAm * .08, .08, .94); x.pressao = lim(x.pressao + (ok ? 17 : 4)); if (!ok) x.falhas = (x.falhas || 0) + 1; return ok;
}
// Fim do jantar. conf = saldo de confiança; firmes = quantas vezes você apertou
function fimLabia(E, k, conf, firmes) {
  const x = E.gente[k], n = GENTE[k].nome.split(' ')[0], f = GENTE[k].cara.fem; x.jantAm++;
  if (x.pressao >= 100) { cancelar(E, k); x.coag = 1; x.finge = 0; x.total = 1; x.medo = 100; x.cala = 0; x.reac = 'cede'; return { bom: 1, t: `Acabou a resistência. ${n} cede totalmente: vai votar como você mandar, sem perguntar. Está na sua mão, e vai ficar por muito tempo.`, m: aplicar(E, { p: { [k]: -15 }, susp: 4 }) }; }
  if (conf >= 2) { cancelar(E, k); const tinha = x.coag; Object.assign(x, { coag: 0, total: 0, finge: 0, medo: 0, cala: 0, ameacado: 0, reac: null }); x.conv = lim(x.conv + 12, -20, 40); return { bom: 1, t: `Você levou ${n} na lábia. ${tinha ? 'Não é mais medo que segura, é confiança.' : 'A ameaça ficou pra trás, e ' + ela(k) + ' até comenta o seu projeto com simpatia.'}`, m: aplicar(E, { p: { [k]: Math.max(8, 50 - x.rel) }, susp: -5 }) }; }
  const fraca = (firmes ? (x.falhas || 0) >= 2 && Math.random() * 100 < x.efetivo + 15 : conf <= -2); x.falhas = 0;
  if (fraca) { cancelar(E, k); x.coag = 0; x.cala = 0; x.reac = 'denuncia'; agenda(E, k, 'reacao', 1); return { t: `Foi pior do que não ter convidado. ${n} sai da mesa digitando no celular.`, m: aplicar(E, { p: { [k]: -12 }, susp: 5 }) }; }
  E.pend.forEach(p => { if (p.k === k) p.sem = Math.max(p.sem, E.sem + 2); }); if (!x.coag) x.cala = 1; else x.medo = Math.min(100, x.medo + 15);
  const resta = 3 - x.jantAm; if (resta <= 0 && !x.coag) { x.reac = x.efetivo > 45 ? 'denuncia' : 'some'; cancelar(E, k); x.cala = 0; agenda(E, k, 'reacao', 1); return { t: `Três jantares e ${n} não cedeu. Agora ${ela(k)} vai agir, e você não sabe como.`, m: aplicar(E, { susp: 4 }) }; }
  return { t: firmes ? `${n} sai ${f ? 'abalada' : 'abalado'}, mas ainda não cedeu. O medo está em ${Math.round(x.pressao)}%. ${resta > 0 ? 'Mais um jantar pode resolver.' : ''}` : `${n} sai em dúvida. Você ganhou tempo.`, m: aplicar(E, { p: { [k]: firmes ? -4 : 8 }, susp: firmes }) };
}
function vigiar(E, k) {
  const x = E.gente[k], n = GENTE[k].nome.split(' ')[0]; const m = aplicar(E, { limpo: -1, susp: 2 });
  if (x.finge) { x.finge = 0; x.coag = 0; x.medo = 0; x.reac = 'denuncia'; agenda(E, k, 'reacao', 2); return { t: `É mentira. ${n} está gravando todas as conversas e vai votar contra na hora H. Você descobriu a tempo: dá pra tentar um jantar antes que vire denúncia.`, m }; }
  return { t: x.coag ? `${n} está com medo de verdade. Não falou com ninguém. ${x.medo < 45 ? 'Mas o medo está passando.' : ''}` : `${n} ainda não decidiu o que fazer com a sua ameaça. Dá tempo de conversar.`, m };
}
// Frase que resume a situação da pessoa com você, mostrada na ficha
function situacao(E, k) {
  const x = E.gente[k], f = GENTE[k].cara.fem, a = f ? 'a' : 'o';
  if (x.sumiu) return 'Desapareceu depois da sua ameaça. A bancada não vota sem ' + (f ? 'ela' : 'ele') + '.';
  if (x.coag && x.total) return `Cedeu totalmente${x.luto ? ' depois do que aconteceu com a família' : ''}. Faz o que você mandar.`;
  if (x.coag) return `Com medo de você. ${GENTE[k].votos ? 'Vai votar a favor' : 'Vai te ajudar'} enquanto o medo durar (${Math.round(x.medo)}%).`;
  if (x.cala) return `Com medo e em silêncio. Não vota contra, mas ainda não cedeu (medo em ${Math.round(x.pressao)}%).`;
  if (x.ameacado && x.reac === 'semmedo') return 'Você ameaçou e não funcionou. Não te respeita mais.';
  if (x.ameacado) return `Ameaçad${a} na semana ${x.semAmeaca}. ${x.jantAm > 2 ? 'Os jantares acabaram.' : 'Um jantar agora pode mudar tudo.'}`;
  if (x.pago) return 'Recebeu o seu dinheiro. Um dia vai pedir mais.';
  if (x.acordo) return 'Vocês têm um acordo, e você cumpriu.';
  if (x.rel >= 60) return 'Confia em você.'; if (x.rel >= 40) return 'Está ouvindo você com boa vontade.'; if (x.rel >= 20) return 'Ainda desconfia de você.'; return 'Não gosta nada de você.';
}
