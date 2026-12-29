// CONSEQUÊNCIAS: a ameaça vira uma história que se desenrola nas semanas seguintes.
const agenda = (E, k, tipo, em, extra) => E.pend.push({ sem: E.sem + em, k, tipo, ...extra });
const cancelar = (E, k) => { E.pend = E.pend.filter(p => p.k !== k); };
const nomeDe = k => GENTE[k].nome, ela = k => GENTE[k].cara.fem ? 'ela' : 'ele', oa = k => GENTE[k].cara.fem ? 'a' : 'o';

function ameacar(E, k, tipo) {
  const c = GENTE[k], x = E.gente[k], a = AMEACAS[tipo], n = c.nome.split(' ')[0];
  x.ameacado = tipo; x.semAmeaca = E.sem; E.crimes++;
  let r = sorte(c.reage[tipo === 'carreira' ? 'normal' : tipo]);
  // Ameaçar demais espalha a história: os próximos já chegam preparados
  if (E.ameacas >= 2 && ['cede', 'some', 'ironia', 'finge'].includes(r) && Math.random() < .3 + .15 * E.ameacas) r = 'denuncia';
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
  const l = GENTE[k].reage[x.ameacado === 'familia' ? 'familia' : 'normal'].filter(r => r !== 'ironia'); x.reac = l.length ? sorte(l) : 'contra';
  agenda(E, k, 'reacao', 1 + Math.round(Math.random())); return { t: `Você não ri. Repete tudo, palavra por palavra, mais devagar. ${GENTE[k].choque}`, m: aplicar(E, { susp: 5, p: { [k]: -10 } }) };
}

const NEGAR = ['Negar tudo e dizer que é teatro', 'Convidar pra conversar a sós', 'Cumprir a ameaça'];
// Monta a cena de uma consequência agendada. Devolve {t: título, x: texto, o: [[texto, chave]]}
function cenaArco(E, p) {
  const k = p.k, c = GENTE[k], x = E.gente[k], n = c.nome.split(' ')[0], N = c.nome;
  if (p.tipo === 'reacao') {
    const r = x.reac, txt = c.vem[r] || c.vem.denuncia;
    if (r === 'cede' || r === 'finge') return { t: `${n} aceitou`, x: txt, o: [['Mandar um recado: "não me decepcione"', 'aperta'], ['Dizer que está tudo bem agora', 'acalma']] };
    if (r === 'some') return { t: `${N} sumiu`, x: txt + ` A imprensa quer saber onde ${ela(k)} está.`, o: [['Dizer que não sabe de nada', 'nega'], ['Mandar alguém encontrar e garantir segurança', 'acha']] };
    if (r === 'semmedo') return { t: `${n} não teve medo`, x: txt, o: [['Recuar e deixar esfriar', 'recua'], ['Dobrar a aposta', 'dobra']] };
    if (r === 'contra') return { t: `${n} te ameaçou de volta`, x: txt + (c.votos || k === 'helena' || k === 'aurelio' ? ` O preço do silêncio: "${c.acordo.t}".` : ''), o: [['Fazer o que pede', 'paga'], ['Propor trégua: cada um esquece o que sabe', 'tregua'], ['Pagar pra ver', 'ver']] };
    return { t: `${n} contou tudo`, x: txt, o: [[NEGAR[0], 'nega2'], [NEGAR[1], 'conversa'], ...(x.ameacado === 'familia' ? [[NEGAR[2], 'cumpre']] : [])] };
  }
  if (p.tipo === 'atentado') return { t: `Atentado contra a família de ${N}`, x: `O carro que levava ${c.familia}${c.familia.includes(',') ? ',' : ''} foi atingido por tiros. Ninguém morreu. ${n} aparece na TV sem conseguir falar. O país inteiro lembra do que ${ela(k)} disse na semana passada e olha pra você.`, o: [['Dizer que foi o crime organizado', 'crime'], ['Dizer que foi uma coincidência terrível', 'coinc'], ['Ir até a família e oferecer proteção', 'visita']] };
  if (p.tipo === 'medo') return { t: `${n} está no limite`, x: `${N} te liga às 3 da manhã. "Eu não consigo mais. Não como, não durmo. Todo dia eu acho que alguém vai descobrir."`, o: [['Lembrar do que pode acontecer', 'mais'], ['Soltar: "você está livre"', 'solta'], ['Dar alguma coisa em troca e virar aliado', 'troca']] };
  if (p.tipo === 'quebrou') return { t: `${n} perdeu o medo`, x: `${N} parou de atender suas ligações e foi vist${oa(k)} entrando na redação de um jornal.`, o: [['Correr pra um acordo de última hora', 'corre'], ['Deixar falar e negar', 'nega2']] };
  if (p.tipo === 'maisgrana') return { t: `${n} quer mais`, x: `"Presidente, aquele valor acabou rápido. As coisas estão caras." ${n} bate no bolso do paletó e sorri. Quem se vende uma vez volta pra renegociar.`, o: [['Pagar mais R$ 3 milhões do caixa 2', 'paga3'], ['Mandar embora', 'fora']] };
  return null;
}
function resolverArco(E, p, chave) {
  const k = p.k, c = GENTE[k], x = E.gente[k], n = c.nome.split(' ')[0], N = c.nome, pf = E.gente.aurelio, pfAmigo = pf.rel >= 50 || pf.coag || pf.acordo;
  E.pend = E.pend.filter(q => !(q.k === k && q.tipo === p.tipo && q.sem === p.sem));
  const R = (t, ef, manch) => { if (manch) manchete(E, manch); return { t, m: aplicar(E, ef || {}) }; };
  const prende = medo => { x.coag = 1; x.finge = x.reac === 'finge' ? 1 : 0; x.medo = medo; };
  switch (chave) {
    case 'aperta': prende(Math.min(100, x.medoBase + 15)); return R(`${n} lê o recado e apaga. Está na sua mão. O medo passa com o tempo, então fique de olho.`, { susp: 4 });
    case 'acalma': prende(x.medoBase - 10); return R(`${n} respira aliviad${oa(k)}. Continua na sua mão, com um pouco menos de medo e de raiva.`, { p: { [k]: 8 } });
    case 'nega': x.sumiu = 1; return R(`Sem ${n}, a bancada fica perdida e não vota nem a favor nem contra.`, { susp: 9, aprov: -3 }, `Onde está ${N}? Câmara completa uma semana sem resposta`);
    case 'acha': x.sumiu = 0; x.ameacado = 0; return R(`Encontraram ${n} na casa de uma prima. ${maiuscula(ela(k))} volta escoltad${oa(k)}, sem falar com você. Não vai te denunciar. Também não vai esquecer.`, { limpo: -2, p: { [k]: 14 }, susp: 2 });
    case 'recua': return R('Você nunca mais toca no assunto. A desfeita fica.', { p: { [k]: -4 } });
    case 'dobra': x.reac = 'denuncia'; agenda(E, k, 'reacao', 1); return R(`Você insiste. Desta vez, ${n} liga o gravador na sua frente.`, { susp: 6, p: { [k]: -12 } });
    case 'paga': { x.acordo = 1; const a = c.acordo, falta = Math.max(0, a.custo - E.limpo); return R(`Você entrega tudo o que ${ela(k)} pediu. Os dois envelopes vão pro mesmo triturador.` + (falta ? ' Faltou verba, e tiveram que tirar da merenda. O povo soube.' : ''), { limpo: -a.custo, aprov: (a.aprov || 0) - falta * 2, g: a.g, p: { ...(a.p || {}), [k]: 14 } }, `${N} consegue: ${a.t.toLowerCase()}`); }
    case 'tregua': if (Math.random() * 100 < 35 + E.aprov * .5) return R(`${n} pensa, dá de ombros e aperta a sua mão. Ninguém sabe de nada, ninguém viu nada.`, { p: { [k]: 12 } }); return R(`"Trégua é pra quem está empatado." ${n} vazou metade da pasta no mesmo dia.`, { susp: 15, aprov: -4 }, `Documentos ligam o palácio a acordo secreto`);
    case 'ver': return R(`Não era blefe. A pasta inteira saiu no jornal.`, { susp: 24, aprov: -7, p: { [k]: -20 } }, `${N} entrega documentos contra o presidente`);
    case 'nega2': { const f = pfAmigo ? .5 : 1, cr = E.aprov >= 45; x.coag = 0; return R(cr ? `Você diz que é "narrativa da oposição". Metade do país acredita, porque ainda gosta de você.` : `Você diz que é "narrativa da oposição". Com a sua aprovação baixa, quase ninguém acredita.`, { susp: (cr ? 13 : 22) * f, aprov: cr ? -4 : -8, p: { [k]: -12 } }, `${N} acusa o presidente; palácio nega`); }
    case 'conversa': x.reac = null; return { ...R(`${n} demora três dias pra responder. "Uma conversa. Uma só." Convide pra jantar antes que ${ela(k)} mude de ideia.`, { susp: 9, aprov: -3 }, `${N} acusa o presidente de ameaça`), jantar: k };
    case 'cumpre': E.crimes += 2; agenda(E, k, 'atentado', 1); return R('Você faz uma ligação de 11 segundos. Do outro lado, ninguém fala nada. Não tem mais como desligar.', { susp: 10, aprov: -3 });
    case 'crime': { const ok = pfAmigo || E.gente.otavio.rel > 55; prende(100); x.finge = 0; return ok ? R(`A Polícia Federal confirma a sua versão: facção. ${n} sabe a verdade, retira a denúncia e nunca mais olha pra você.`, { susp: 10, aprov: -2, p: { [k]: -30 } }, 'Polícia aponta facção como autora de atentado') : R(`Você culpa a facção em rede nacional. Aurélio Dantas não confirma nem desmente. Ele só manda buscar o seu registro de chamadas.`, { susp: 32, aprov: -9, p: { [k]: -30, aurelio: -15 } }, 'Diretor da PF não confirma versão do presidente'); }
    case 'coinc': x.sumiu = 1; return R(`"Coincidência" vira a palavra mais buscada do país. ${n} foge com a família pra fora do Brasil.`, { susp: pfAmigo ? 16 : 26, aprov: -10, p: { aurelio: -8 } }, '"Coincidência terrível", diz presidente sobre atentado');
    case 'visita': x.reac = null; x.ameacado = 'familia'; return R(`Você passa a noite no hospital. Uma criança te oferece um biscoito. ${n} te olha do fim do corredor e não entende mais nada.`, { susp: 14, aprov: 3, p: { [k]: 6, aurelio: -5 } }, 'Presidente visita família de parlamentar após atentado');
    case 'mais': x.medo = 85; if (Math.random() < .4) agenda(E, k, 'quebrou', 2); return R(`${n} chora e desliga. Amanhã vai votar como você mandar. Depois de amanhã, ninguém sabe.`, { susp: 6, p: { [k]: -12 } });
    case 'solta': x.coag = 0; x.medo = 0; x.ameacado = 0; return R(`"Livre?" ${n} não acredita. Manda uma mensagem no dia seguinte: "Obrigad${oa(k)}. Eu não vou contar."`, { susp: -5, p: { [k]: 26 } });
    case 'troca': x.coag = 0; x.medo = 0; x.ameacado = 0; x.conv = lim(x.conv + 14, -20, 40); return R(`Você oferece uma saída boa pros dois. ${n} aceita rápido demais. Agora não é medo: é interesse. Dura mais.`, { limpo: -4, p: { [k]: 30 } });
    case 'corre': if (E.limpo >= 4) { x.ameacado = 0; return R(`Você chega antes da matéria. Custou caro, mas a gravação sumiu.`, { limpo: -4, susp: 5, p: { [k]: 10 } }); } return R(`Você chega sem nada pra oferecer. A matéria sai no domingo.`, { susp: 18, aprov: -6 }, `${N} conta como foi chantagead${oa(k)}`);
    case 'paga3': if (E.sujo >= 3) { agenda(E, k, 'maisgrana', 3); return R('Pago. Ele conta na sua frente, nota por nota.', { sujo: -3, susp: 4 }); } x.pago = 0; return R('Seu caixa 2 está vazio. Ele sai batendo a porta e muda de lado.', { susp: 7, p: { [k]: -18 } });
    case 'fora': x.pago = 0; return R('Ele sai assobiando. No dia seguinte, tem um jornalista perguntando sobre um envelope.', { susp: 10, p: { [k]: -20 } });
  }
}
// Resultado do jantar em que você tenta levar na lábia. pontos de -3 a 3
function fimLabia(E, k, pts) {
  const x = E.gente[k], n = GENTE[k].nome.split(' ')[0]; x.conversou = 1;
  if (pts >= 2) { cancelar(E, k); const tinha = x.coag; x.coag = 0; x.finge = 0; x.medo = 0; x.ameacado = 0; x.reac = null; x.conv = lim(x.conv + 12, -20, 40); const alvo = 50 - x.rel; return { bom: 1, t: `Você levou ${n} na lábia. ${tinha ? 'Não é mais medo que segura, é confiança.' : 'A ameaça ficou pra trás, e ' + ela(k) + ' até comenta o seu projeto com simpatia.'}`, m: aplicar(E, { p: { [k]: Math.max(8, alvo) }, susp: -5 }) }; }
  if (pts >= 0) { E.pend.forEach(p => { if (p.k === k) p.sem += 2; }); if (x.coag) x.medo = Math.min(100, x.medo + 15); return { t: `${n} sai em dúvida. Você ganhou tempo, não ganhou ${GENTE[k].cara.fem ? 'a pessoa' : 'o homem'}.`, m: aplicar(E, { p: { [k]: 8 } }) }; }
  cancelar(E, k); x.coag = 0; x.reac = 'denuncia'; agenda(E, k, 'reacao', 1); return { t: `Foi pior do que não ter convidado. ${n} sai da mesa digitando no celular.`, m: aplicar(E, { p: { [k]: -12 }, susp: 5 }) };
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
  if (x.coag) return `Com medo de você. ${GENTE[k].votos ? 'Vai votar a favor' : 'Vai te ajudar'} enquanto o medo durar (${Math.round(x.medo)}%).`;
  if (x.ameacado && x.reac === 'semmedo') return 'Você ameaçou e não funcionou. Não te respeita mais.';
  if (x.ameacado) return `Ameaçad${a} na semana ${x.semAmeaca}. ${x.conversou ? 'Vocês já conversaram sobre isso.' : 'Um jantar agora pode evitar o pior.'}`;
  if (x.pago) return 'Recebeu o seu dinheiro. Um dia vai pedir mais.';
  if (x.acordo) return 'Vocês têm um acordo, e você cumpriu.';
  if (x.rel >= 60) return 'Confia em você.'; if (x.rel >= 40) return 'Está ouvindo você com boa vontade.'; if (x.rel >= 20) return 'Ainda desconfia de você.'; return 'Não gosta nada de você.';
}
