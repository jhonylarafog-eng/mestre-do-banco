// CONTEXTO: entende a frase da lei (quem, o quê, quanto) e escreve perguntas, argumentos e reações sobre ela.
const NOMES_PROPRIOS = { brasil: 'Brasil', neymar: 'Neymar', deus: 'Deus', argentina: 'Argentina', flamengo: 'Flamengo', corinthians: 'Corinthians', palmeiras: 'Palmeiras', sus: 'SUS', stf: 'STF', whatsapp: 'WhatsApp', tiktok: 'TikTok', instagram: 'Instagram', facebook: 'Facebook', uber: 'Uber', pix: 'Pix', anitta: 'Anitta', brasilia: 'Brasília', eua: 'EUA', cascavel: 'Cascavel' };
const arrumaNomes = t => t.replace(/[\p{L}]+/gu, w => NOMES_PROPRIOS[semAcento(w)] || w);
const minus = t => { const w = /^[\p{L}]+/u.exec(t); return w && NOMES_PROPRIOS[semAcento(w[0])] ? t : t.charAt(0).toLowerCase() + t.slice(1); };
const comArtigo = s => /^(o|a|os|as|um|uma|tod[oa]s?|cada|quem|meus?|minhas?|seus?|suas?|qualquer)\b/i.test(s) || NOMES_PROPRIOS[semAcento(s.split(' ')[0])] ? s : (/a$/i.test(s.split(' ')[0]) ? 'a ' : 'o ') + s;
// Na boca de quem ouve, "minha mãe" vira "sua mãe"
const praOutro = s => s.replace(/\b(minhas?|meus?|eu|mim)\b/gi, w => ({ minha: 'sua', minhas: 'suas', meu: 'seu', meus: 'seus', eu: 'o senhor', mim: 'o senhor' }[w.toLowerCase()] || w));
const comPrep = (s, m) => { const x = /^(o|a|os|as)\s+/i.exec(s); return x ? m[x[1].toLowerCase()] + ' ' + s.slice(x[0].length) : m[''] + ' ' + s; };
const praS = s => comPrep(s, { o: 'pro', a: 'pra', os: 'pros', as: 'pras', '': 'pra' }), deS = s => comPrep(s, { o: 'do', a: 'da', os: 'dos', as: 'das', '': 'de' });
const plural = s => /^(os|as|todos|todas)\b/i.test(s);
const COLETIVO = /^(os|as|todos?|todas?|cada|quem|qualquer|ninguem|o povo|o brasil|o brasileiro|a populacao|trabalhador|o trabalhador|professor|o professor|a familia|familia|gente|a gente|pobre|o pobre|idoso|aposentad|estudante|mulher|homem|crianca|mae|pai|quem|pessoas|deputad|politic|senador|vereador|ministr|salario|o salario|servidor|policia|motoboy|motorista|enfermeir|medic|agricultor|o agro|toda)/;

// Descobre o tipo da frase e separa as partes
function lerFrase(txt) {
  const f = separar(txt); // "proibido chorar" é sobre uma ação, "proibir o Carnaval" é sobre uma coisa
  if (f.tipo === 'proibe' && /^\S{2,}(ar|er|ir)\b/i.test(f.Z) && !/^(celular|lugar|bar|mar|jantar|mulher|açúcar|acucar|militar|dólar|dolar|colar|escolar|radar|altar)\b/i.test(f.Z)) return { tipo: 'naopode', S: 'ninguém', V: f.Z, N: '' };
  return f;
}
function separar(txt) {
  // tira o começo que não muda o sentido: "A partir de hoje", "Quero que", "Criar uma lei que"
  let t = txt.replace(/[.!?]+$/, ''); for (let i = 0; i < 2; i++) t = t.replace(/^(?:a partir de (?:hoje|agora|amanhã|já|janeiro|segunda|\d{4}),?|de hoje em diante,?|agora,?|(?:eu )?quero que|(?:criar |fazer )?(?:uma )?lei (?:que diz )?(?:que|onde|em que|pra|para)|(?:eu )?decreto que|que)\s+/i, ''); let m;
  const pega = (re, f) => { m = re.exec(t); return m && f(m); };
  return pega(/^(?:aumentar |subir |passar |colocar )?(?:o )?sal[áa]rio(?:s)?(?: m[íi]nimo)?\s+(?:de|pra|para|em|a|vai ser|vai pra)\s+(.+)$/i, m => ({ tipo: 'salario', V: m[1] })) ||
    pega(/^(?:trocar|substituir|mudar)\s+(.+?)\s+(?:por|pra|para)\s+(.+)$/i, m => ({ tipo: 'troca', Z: minus(m[1]), Y: m[2] })) ||
    pega(/^(?:(?:pena de morte|morte) (?:pra|para|a|de)|matar|executar|fuzilar)\s+(.+)$/i, m => ({ tipo: 'mata', A: minus(m[1]) })) ||
    pega(/^(.+?)\s+(?:vai|vão|deve|devem|será|serão|tem que)\s*(?:ser)?\s*(?:mort\w+|morrer|executad\w+|fuzilad\w+).*$/i, m => ({ tipo: 'mata', A: minus(m[1]) })) ||
    pega(/^(?:prender|prisão(?: perpétua)? (?:pra|para|de)|cadeia (?:pra|para)|prisao (?:pra|para))\s+(.+)$/i, m => ({ tipo: 'prende', A: minus(m[1]) })) ||
    pega(/^(.+?)\s+(?:vai|vão|deve|devem|será|serão|tem que|têm que)\s*(?:ser\s+)?(?:pres[oa]s?|pra cadeia|para a cadeia|parar na cadeia)\b.*$/i, m => ({ tipo: 'prende', A: minus(m[1]) })) ||
    pega(/^(.+?)\s+(?:vai ser|vão ser|será|serão|é|são|fica|ficam|passa a ser|passam a ser)\s+obrigad\w+\s+a\s+(.+)$/i, m => ({ tipo: 'obriga', S: minus(m[1]), V: m[2] })) ||
    pega(/^(?:é|será|fica|vai ser)?\s*obrigatóri\w+\s+(?:o uso de |usar )(.+)$/i, m => ({ tipo: 'obriga', S: 'todo mundo', V: 'usar ' + m[1] })) ||
    pega(/^(?:é|será|fica|vai ser)?\s*obrigatóri\w+\s+(.+)$/i, m => ({ tipo: 'obriga', S: 'todo mundo', V: m[1] })) ||
    pega(/^(.+?)\s+(?:(?:vai|vão)\s+)?(?:ter|tem|têm|terá|terão)\s+(?:que|de)\s+(\S+r(?:-se)?\b.*)$/i, m => ({ tipo: 'obriga', S: minus(m[1]), V: m[2] })) ||
    pega(/^(.+?)\s+(?:deve|devem|deverá|deverão|precisa|precisam|vai precisar|vão precisar)\s+(\S+r\b.*)$/i, m => ({ tipo: 'obriga', S: minus(m[1]), V: m[2] })) ||
    pega(/^(?:é|será|fica|está|vai ser)?\s*proibid\w+\s+(?:de\s+)?(.+)$/i, m => ({ tipo: 'proibe', Z: minus(m[1]) })) ||
    pega(/^(ninguém|nenhum\w*\s.+?)\s+(?:mais\s+)?(?:pode|poderá|vai poder|vai)\s+(?:mais\s+)?(\S+r\b.*)$/i, m => ({ tipo: 'naopode', S: minus(m[1]), V: m[2], N: '' })) ||
    pega(/^(.+?)\s+não\s+(?:pode|podem|poderá|poderão|vai poder|vão poder|vai|vão)\s+(?:mais\s+)?(\S+r\b.*)$/i, m => ({ tipo: 'naopode', S: minus(m[1]), V: m[2], N: 'não ' })) ||
    pega(/^(?:o\s+)?governo\s+(?:vai pagar|paga|pague|pagar|pagará|vai bancar|banca|banque)\s+(.+)$/i, m => ({ tipo: 'gratis', Z: minus(m[1]) })) ||
    pega(/^(.+?)\s+((?:vai|vão|deve|devem|pode|podem|passa a|passam a)\s+)?(ganha\w*|recebe\w*|ter direito a|tem direito a|têm direito a|terá|terão|ter)\s+(.+)$/i, m => ({ tipo: 'ganha', S: minus(m[1]), V: ((m[2] || '') + m[3]).trim().toLowerCase(), C: m[4] })) ||
    pega(/^(?:dar|dê|doar|entregar|pagar)\s+(.+?)\s+(pra|para|pro|pros|pras|ao|à|aos|às)\s+(.+)$/i, m => { const ar = { pro: 'o ', ao: 'o ', pros: 'os ', aos: 'os ', pras: 'as ', 'às': 'as ', 'à': 'a ' }[m[2].toLowerCase()] || ''; return { tipo: 'ganha', S: ar + m[3], V: plural(ar + m[3]) ? 'vão ganhar' : 'vai ganhar', C: m[1] }; }) ||
    pega(/^(?:proibir|banir|proibição (?:de|do|da)|proibido|acabar com|fim (?:de|do|da|dos|das)|extinguir)\s+(.+)$/i, m => ({ tipo: 'proibe', Z: minus(m[1]) })) ||
    pega(/^(.+?)\s+(?:é|são|fica|ficam|será|vai ser)\s+(?:proibid\w+|crime|ilega\w+)(.*)$/i, m => ({ tipo: 'proibe', Z: minus(m[1] + m[2]) })) ||
    pega(/^(?:obrigar)\s+(.+?)\s+a\s+(.+)$/i, m => ({ tipo: 'obriga', S: minus(m[1]), V: m[2] })) ||
    pega(/^(.+?)\s+(?:é obrigad\w+ a|são obrigad\w+ a|tem que|têm que|deve|devem|precisa|precisam)\s+(.+)$/i, m => ({ tipo: 'obriga', S: minus(m[1]), V: m[2] })) ||
    pega(/^(.+?)\s+(?:grátis|gratis|gratuit\w+|de graça|livre)\b(.*)$/i, m => ({ tipo: 'gratis', Z: minus(m[1]) })) ||
    pega(/^(.+?)\s+(?:vira|viram|virar|vai virar|vão virar|vai ser|vão ser|será|serão|passa a ser|se torna)\s+(?!obrigad|proibid)(.+)$/i, m => ({ tipo: 'vira', S: comArtigo(minus(m[1])), Y: m[2] })) ||
    pega(/^(?:criar|construir|fazer|ter|instalar|liberar|legalizar|permitir)\s+(.+)$/i, m => ({ tipo: 'cria', Z: minus(m[1]) })) ||
    pega(/^(.+?)\s+em\s+(tod[oa]s?|cada)\s+(.+)$/i, m => ({ tipo: 'espalha', Z: minus(m[1]), L: m[2] + ' ' + m[3] })) || { tipo: 'outro' };
}

const CTX = {
  ganha: f => { const { S, V, C } = f, um = !COLETIVO.test(semAcento(S)), M = maiuscula(S);
    return um ? { q: [`Vamos ver se eu entendi: ${S} ${V} ${C}. E o resto do país fica com o quê?`, `O senhor está ficando louco? Por que logo ${S}?`, `Por que ${S} deveria ficar com ${C}? O que foi que fez pra merecer isso?`, `Eu li duas vezes. ${M} ${V} ${C}. Quem paga essa conta?`],
      a: { bolso: `Isso é investimento. Cada real que vai ${praS(S)} volta três pro seu bolso.`, ordem: `Melhor na mão de uma pessoa só do que sumindo na mão de mil políticos.`, familia: `Pensa ${comPrep(S, { o: 'no', a: 'na', os: 'nos', as: 'nas', '': 'em' })} como alguém da sua família. Você não ia querer ajudar?`, liberdade: `${M} vai gastar como quiser, sem governo mandando. Um dia pode ser você.`, justica: `${M} merece. A vida ${deS(S)} anda muito sofrida.`, patria: `O mundo inteiro vai falar do Brasil por causa disso.` },
      b: [`Se ${S} trouxer mesmo esse retorno, eu consigo defender.`, `É loucura. Mas o senhor explica de um jeito que quase faz sentido.`], r: [`O senhor quer que eu volte pra casa e diga que ${S} ${V} ${C}? Não dá.`, `Isso não explica por que tem que ser ${S}.`] } :
      { q: [`Bonito no papel: ${S} ${V} ${C}. E de onde vai sair isso?`, `Já fez a conta de quanto custa? ${M} ${V} ${C}. É muita gente.`, `E quem ficou de fora vai aceitar que ${S} ${V} ${C}?`, `Todo presidente promete. Por que desta vez ${S} ${V} mesmo ${C}?`],
      a: { bolso: `É ${C} que ninguém vai mais ter que pagar do próprio bolso.`, ordem: `Quem tem o que precisa não arruma confusão. Isso acalma o país.`, familia: `Imagina isso chegando na sua casa na semana que vem.`, liberdade: `Com isso garantido, cada um cuida da própria vida sem depender de favor.`, justica: `Hoje só rico tem ${C}. Agora vai ser pra todo mundo.`, patria: `Nenhum país do mundo oferece isso. O Brasil vai ser o primeiro.` },
      b: [`Se sair do papel, o meu pessoal vai gostar muito.`, `Tá. Isso eu consigo explicar na rua.`], r: [`E o dinheiro pra isso? O senhor não respondeu.`, `Prometer ${C} é fácil. Quero ver entregar.`] }; },
  mata: ({ A }) => ({ q: [`O senhor quer matar ${A}? Repete isso olhando pra mim.`, `Matar gente por causa disso? O senhor está ficando louco?`, `E se for o meu filho? E se for o seu?`, `Quem foi que te deu a ideia de matar ${A}?`],
    a: { bolso: `Pensa no tempo e no dinheiro que o país perde com ${A}.`, ordem: `Em uma semana ninguém mais vai fazer isso. A lei nem vai precisar ser usada.`, familia: `Dentro de casa, todo mundo vai se comportar muito melhor.`, liberdade: `É só não fazer. Todo o resto continua liberado.`, justica: `Vale igual pro rico e pro pobre. Ninguém escapa.`, patria: `Nenhum outro país teve essa ideia. Nem perguntaram por quê.` },
    b: [`Eu não acredito que estou dizendo isso, mas entendi a sua lógica.`, `Se ninguém for morto de verdade... talvez.`], r: [`O senhor está falando de matar gente, presidente. Gente.`, `Não tem argumento no mundo que me faça votar pela morte de alguém por isso.`] }),
  prende: ({ A }) => ({ q: [`Cadeia pra ${A}? E vai caber todo mundo?`, `O senhor já contou quanta gente isso dá? ${maiuscula(A)}...`, `E se for alguém da sua família, vai preso também?`, `Quem vai decidir isso? Um juiz ou o senhor?`],
    a: { bolso: `Você sabe quanto o país perde por causa de ${A}?`, ordem: `Prende dez, e os outros param no dia seguinte.`, familia: `Você vai poder criar os seus filhos longe desse tipo de coisa.`, liberdade: `Quem não faz isso não tem nada pra temer.`, justica: `Rico ou pobre, fez, vai preso. Sem advogado caro resolvendo.`, patria: `O Brasil vai deixar de ser o país onde ninguém é punido.` },
    b: [`Se valer pra todo mundo mesmo, o meu pessoal aplaude.`, `Tem dia que eu também penso assim.`], r: [`Prender ${A}? Isso não é crime em lugar nenhum do mundo.`, `Hoje são eles. Amanhã sou eu.`] }),
  naopode: ({ S, V, N }) => ({ q: [`Por que ${S} ${N}pode ${V}? O que tem de errado nisso?`, `E quem for pego? O que acontece?`, `${maiuscula(S)} ${N}vai mais poder ${V}. Quem vai fiscalizar isso?`, `E o senhor, vai parar de ${V} também?`],
    a: { bolso: `Pensa no dinheiro que se perde com isso de ${V}.`, ordem: `Metade dos problemas começa quando alguém resolve ${V}.`, familia: `Sobra mais tempo pra ficar em casa com quem importa.`, liberdade: `Uma preocupação a menos. O resto do dia continua seu.`, justica: `A regra é uma só, e vale até pro presidente.`, patria: `O mundo vai copiar a gente quando ver que funciona.` },
    b: [`Pensando bem, ${V} nem faz tanta falta assim.`, `É estranho, mas eu entendi aonde o senhor quer chegar.`], r: [`O senhor quer mandar até nisso?`, `Ninguém vai parar de ${V} porque o governo mandou.`] }),
  proibe: ({ Z }) => ({ q: [`O que ${Z} te fez, presidente?`, `Acabar com ${Z}? Sabe quanta gente vive disso?`, `Quem vai fiscalizar ${Z}? Um policial pra cada brasileiro?`, `E quem gosta de ${Z.replace(/^(o|a|os|as) /i, '')} faz o quê da vida?`],
    a: { bolso: `Você vai ver quanto dinheiro sobra no mês sem ${Z}.`, ordem: `Metade da confusão deste país começa com ${Z}.`, familia: `Sem ${Z}, sobra tempo pra ficar com quem importa.`, liberdade: `Você vai se libertar ${deS(Z)}. Ainda vai me agradecer.`, justica: `Só quem tem dinheiro aproveita ${Z} de verdade. Agora ficou igual pra todo mundo.`, patria: `O Brasil vai mostrar pro mundo que vive muito bem sem ${Z}.` },
    b: [`Pensando bem, eu também não ia sentir tanta falta.`, `Faz algum sentido. Nunca tinha olhado por esse lado.`], r: [`O povo vai pra rua no primeiro dia sem ${Z}.`, `O senhor não me convenceu de que o problema do Brasil é ${Z}.`] }),
  obriga: ({ S, V }, _, vai = V.replace(/^ir\s+/i, '')) => ({ q: [`E quem não quiser ${V}? Vai preso?`, `Obrigar ${S} a ${V}... quem vai conferir isso, casa por casa?`, `Por que o governo tem que decidir se ${S} deve ${V}?`, `O senhor vai dar o exemplo? Vai ${vai} também?`],
    a: { bolso: `Olha o mercado que nasce quando ${S} tiver que ${V}. É emprego que não acaba mais.`, ordem: `Regra simples: ${V}. Acabou a discussão.`, familia: `Imagina a família inteira reunida pra ${V}.`, liberdade: `Depois de ${V}, o resto do dia é todo seu.`, justica: `Do porteiro ao banqueiro, todo mundo vai ter que ${V}. Sem jeitinho.`, patria: `Em um ano, ninguém no mundo vai ${vai} melhor que o brasileiro.` },
    b: [`Se valer pra todo mundo, até pro senhor, eu topo conversar.`, `No fundo, muita gente já devia ${V} mesmo.`], r: [`Ninguém me obriga a ${V}. Nem o senhor.`, `Isso é problema de cada um, presidente.`] }),
  gratis: ({ Z }) => ({ q: [`${maiuscula(Z)} de graça. E quem paga?`, `De graça pra todo mundo ou só pra quem precisa?`, `Já calculou a fila que vai dar com ${Z} de graça?`, `E quem ganha dinheiro com ${Z} hoje, vai viver de quê?`],
    a: { bolso: `É um gasto a menos no seu mês: ${Z} por conta do governo.`, ordem: `De barriga cheia e cabeça fria, ninguém briga.`, familia: `Domingo, a família toda junta, e ${Z} sem gastar um real.`, liberdade: `Você não vai mais escolher entre ${Z} e pagar a conta de luz.`, justica: `Rico nunca precisou se preocupar com ${Z}. Agora é a sua vez.`, patria: `O Brasil vai ser o único país do mundo com ${Z} de graça.` },
    b: [`Se tiver mesmo pra todo mundo, o meu pessoal assina hoje.`, `Isso o povo entende sem eu precisar explicar.`], r: [`De graça não existe. Alguém vai pagar, e o senhor não disse quem.`, `Vai acabar em dois dias, e a culpa vai ser minha.`] }),
  vira: ({ S, Y }) => ({ q: [`${maiuscula(S)} virar ${Y}... o senhor falou isso em voz alta antes de mandar pra cá?`, `E o que muda na vida das pessoas quando ${S} virar ${Y}?`, `Quem foi que pediu isso? ${maiuscula(S)}, ${Y}?`, `Me explica como se eu tivesse cinco anos: por que ${S} tem que virar ${Y}?`],
    a: { bolso: `Quando ${S} virar ${Y}, vai girar dinheiro no país inteiro.`, ordem: `Pior do que está não fica. Pelo menos agora tem uma regra.`, familia: `As crianças vão crescer achando isso a coisa mais normal do mundo.`, liberdade: `Ninguém perde nada com isso. Cada um continua na sua.`, justica: `Chega de sempre a mesma coisa. Chegou a vez ${deS(S)}.`, patria: `Só no Brasil ${S} vai ser ${Y}. O mundo vai morrer de inveja.` },
    b: [`É tão estranho que pode dar certo.`, `Tá. Explicado assim, eu até consigo defender.`], r: [`Eu não vou subir na tribuna pra dizer que ${S} vai virar ${Y}.`, `O senhor não respondeu pra que serve isso.`] }),
  cria: ({ Z }) => ({ q: [`Pra que o Brasil precisa de ${Z.replace(/^(o|a|os|as) /i, '')}?`, `E depois que tiver ${Z}, o senhor vai fazer o quê com isso?`, `Quanto custa ${Z}? E quem vai cuidar?`, `Os vizinhos do Brasil já sabem que o senhor quer ${Z}?`],
    a: { bolso: `Isso traz obra, emprego e dinheiro pro país inteiro.`, ordem: `Com ${Z}, ninguém mais vai mexer com a gente.`, familia: `Sua família vai dormir mais tranquila sabendo disso.`, liberdade: `País livre faz o que quer, sem pedir licença pra ninguém.`, justica: `Só os países ricos podem ter ${Z}? Por quê?`, patria: `Chega de ser o país do futuro. Com ${Z}, o futuro chegou.` },
    b: [`Dá medo. Mas eu entendo a vontade de ser respeitado.`, `Se for bem cuidado, pode ser bom pro país.`], r: [`Com tanta coisa faltando no país, o senhor quer gastar com isso?`, `Isso vai dar problema, e não vai ser pequeno.`] }),
  salario: ({ V }) => ({ q: [`${maiuscula(V)}? E a padaria da esquina paga isso como?`, `De onde vai sair o dinheiro pra pagar ${V} pra todo mundo?`, `E quando o preço de tudo subir junto?`, `Se é tão fácil pagar ${V}, por que ninguém fez antes?`],
    a: { bolso: `Com ${V} na mão, o povo compra, e a loja vende.`, ordem: `Barriga cheia é a melhor política de segurança que existe.`, familia: `Pai e mãe vão poder largar o segundo emprego.`, liberdade: `Livre é quem não deve pro cartão.`, justica: `Quem levanta o país às 5 da manhã merece ganhar ${V}.`, patria: `Vamos ter salário de primeiro mundo.` },
    b: [`Se não quebrar quem paga, o meu pessoal faz festa.`, `Isso eu consigo defender de cabeça erguida.`], r: [`O senhor não disse de onde sai o dinheiro.`, `Vai fechar comércio no primeiro mês.`] }),
  troca: ({ Z, Y }) => ({ q: [`O que tem de errado com ${Z}?`, `Trocar ${Z} por ${Y}? O senhor está falando sério?`, `Quem pediu pra trocar ${Z}?`, `E quem gosta ${deS(Z)} do jeito que é hoje?`],
    a: { bolso: `Você sabe quanto custa manter ${Z}? Com ${Y}, sobra dinheiro.`, ordem: `Uma regra nova, e acabou a discussão sobre ${Z}.`, familia: `Seus filhos vão gostar muito mais de ${Y}.`, liberdade: `Ninguém escolheu ${Z}. Agora a gente está escolhendo.`, justica: `${maiuscula(Z)} foi coisa decidida por meia dúzia. ${maiuscula(Y)} é do povo.`, patria: `Nada é mais brasileiro que ${Y}.` },
    b: [`Confesso que ${Y} tem mais a minha cara.`, `É estranho, mas tem gente que vai adorar.`], r: [`Mexer com ${Z} é comprar briga com o país inteiro.`, `Tem coisa que não se troca, presidente.`] }),
  espalha: ({ Z, L }) => ({ q: [`${maiuscula(Z)} em ${L}. Quanto custa e quem vai cuidar?`, `Por onde começa? Pelo bairro rico ou pelo pobre?`, `Já prometeram ${Z} antes. O que muda agora?`, `Em ${L} mesmo, ou só onde tem voto?`],
    a: { bolso: `É ${Z} sem você ter que pagar do próprio bolso.`, ordem: `Onde tem ${Z}, tem menos problema na rua.`, familia: `Imagina ${Z} pertinho da sua casa.`, liberdade: `Com ${Z} por perto, você organiza a vida do seu jeito.`, justica: `Bairro rico já tem. Falta chegar em ${L}.`, patria: `País sério tem ${Z} em ${L}.` },
    b: [`Isso é o tipo de coisa que eu queria votar mais vezes.`, `Se sair do papel, eu coloco o meu nome embaixo.`], r: [`Construir é fácil. Quem paga a conta todo mês?`, `Eu já vi essa placa de obra antes.`] }),
  outro: (f, c) => ({ q: [`"${c}". É isso mesmo que está escrito aqui? Me explica.`, `Eu li "${c}" três vezes. Quem foi que pediu isso?`, `O que muda amanhã na vida das pessoas com "${c}"?`, `O senhor está falando sério com "${c}"?`],
    a: { bolso: `Eu fiz a conta: "${c}" sai mais barato do que deixar tudo como está.`, ordem: `Com "${c}" virando lei, acaba a discussão.`, familia: `Daqui a um ano, sua família vai perguntar como vivia sem "${c}".`, liberdade: `"${c}" é uma preocupação a menos pra você.`, justica: `"${c}" vai valer igual pro porteiro e pro banqueiro.`, patria: `O primeiro país do mundo com "${c}". Vai sair em todo jornal.` },
    b: [`Eu achei que "${c}" era piada. Talvez não seja.`, `Se o senhor explicar assim na TV, muita gente compra.`], r: [`Eu não vou defender "${c}" na frente dos meus eleitores.`, `O senhor falou bastante e não explicou "${c}".`] })
};
// Assuntos que mudam alguns argumentos
const TEMPERO = [
  { re: /\blua\b|marte|espaco|planeta|foguete/, a: { ordem: 'Os americanos pousaram seis vezes na Lua. A gente vai fazer disso rotina.', familia: 'Imagina a foto da família inteira lá em cima, que coisa linda.' } },
  { re: /neymar|futebol|selecao|copa|hexa|jogador|estadio/, a: { familia: 'Com isso o Hexa vem. Imagina a família toda junta na final.' } },
  { re: /feriado|folga|segunda|sexta/, a: { familia: 'É mais um dia pra almoçar com quem você ama.', liberdade: 'Esse dia vai ser seu, não do seu chefe.' } },
  { re: /cachorro|gato\b|capivara|papagaio|bicho|animal|cavalo|galinha/, a: { familia: 'Bicho em casa une a família. Todo mundo sabe disso.', ordem: 'Animal não pede aumento, não faz greve e não desvia verba.' } },
  { re: /celular|internet|whatsapp|tiktok|instagram|postage|rede social|carinha/, a: { familia: 'Todo mundo vai voltar a se olhar na cara na hora do almoço.' } }
];

// AS DUAS MENTIRAS BONITAS: toda lei ganha uma promessa de trilhões e uma de liderança mundial, no assunto dela.
// O primeiro assunto que combinar vale. O texto já vem com "em", "na" ou "no".
const BICHOS = { capivara: 'da capivara', cachorro: 'do cachorro', gato: 'do gato', papagaio: 'do papagaio', galinha: 'da galinha', cavalo: 'do cavalo', pombo: 'do pombo', jacare: 'do jacaré', macaco: 'do macaco', vaca: 'da vaca', burro: 'do burro', bicho: 'dos bichos', animal: 'dos animais', animais: 'dos animais' };
const SETORES = [
  [/jogo do bicho|aposta|cassino|loteria|\bbets?\b/, 'na indústria das apostas'],
  [/\blua\b|\bmarte\b|espaco|planeta|foguete|\bsol\b/, 'em exploração espacial'], [/alienigena|disco voador|\bet\b/, 'em contato com outros planetas'], [/dinossauro/, 'em ressurreição de dinossauro'], [/viajar no tempo/, 'em viagem no tempo'], [/bomba|nuclear|atomica/, 'em tecnologia nuclear'], [/neymar|futebol|selecao|copa|hexa|estadio|jogador/, 'na indústria do futebol'],
  [/peruca|cabelo|careca|bigode|barba|maquiagem/, 'na indústria da beleza'], [/crocs|chinelo|roupa|cueca|calcinha|sunga|bone\b|sapato|terno/, 'na moda'], [/chorar|triste|sorrir|\brir\b|feliz|abraco|beij/, 'em saúde emocional'], [/dormir|soneca|cochilo|\bsono\b|cama/, 'na ciência do sono'],
  [/churrasco|picanha|carne/, 'na gastronomia do churrasco'], [/cerveja|cachaca|bebida|\bbar\b/, 'na indústria da bebida'], [/cafe\b|pao de queijo|coxinha|pizza|feijao|arroz|comida|almoco|acai|chocolate/, 'em gastronomia'], [/carnaval|festa|balada/, 'na indústria da festa'], [/pagode|funk|sertanejo|musica|hino|cantar/, 'na indústria da música'],
  [/carinha|emoji|postage|comentari|curtida|reagir|reage/, 'em educação digital'], [/internet|celular|whatsapp|tiktok|instagram|videogame|robo|inteligencia artificial/, 'em tecnologia digital'], [/namor|casar|casamento|casad|divorci|solteir|\bex\b|corno|traicao/, 'em relacionamento humano'],
  [/feriado|folga|ferias|jornada|6x1|trabalhar (menos|depois)|segunda|sexta/, 'em qualidade de vida'], [/salario|renda|auxilio|bolsa/, 'em poder de compra'], [/\bsus\b|hospital|saude|medic|remedio|vacina|dentista/, 'em medicina'], [/escola|professor|creche|faculdade|universidade|estud|aula/, 'em educação'],
  [/aluguel|\bcasas?\b|moradia|apartamento/, 'na construção civil'], [/onibus|metro\b|carro|moto\b|gasolina|bicicleta|aviao|trem/, 'em mobilidade'], [/soja|fazenda|agro|\bgado\b|boi\b|plant|horta|arvore|floresta|amazonia/, 'no agronegócio sustentável'], [/arma|pistola|fuzil|exercito|guerra|invadir/, 'na indústria da defesa'], [/argentina|paraguai|chile|estados unidos|portugal|comprar o/, 'em diplomacia'],
  [/igreja|deus|biblia|reza|orar\b/, 'no turismo da fé'], [/impost|taxa|tribut|dinheiro|milh|bilh|arrecad|banco|pix/, 'no mercado financeiro'], [/pres[oa]\b|prender|cadeia|prisao|crime|bandid|ladrao|matar|mort|execut|22h|noite/, 'em segurança pública'], [/politic|deputad|senador|ministr|governador|prefeit|congresso|eleic|presidente/, 'em gestão pública'], [/praia|sol\b|viaj|turis|mar\b/, 'no turismo']
];
function mentiras(f, nome, s, h) {
  const bicho = !/jogo do bicho/.test(s) && Object.keys(BICHOS).find(b => new RegExp('\\b' + b + 's?\\b').test(s)), achou = bicho ? 'na economia ' + BICHOS[bicho] : (SETORES.find(x => x[0].test(s)) || [])[1];
  const acao = /^(obriga|naopode)$/.test(f.tipo) && f.tipo === 'obriga' && f.V.length < 45 ? 'na arte de ' + f.V : null, em = achou || acao, n = 15 + h % 46, x = 7 + h % 13, k = 12 + (h >>> 3) % 70, e = (h >>> 5) % 3;
  const D = em ? [`A gente vai atrair um investimento gigantesco ${em}. A equipe econômica calcula um retorno de ${n} trilhões de reais por ano pro Brasil.`, `Cada real investido ${em} volta multiplicado por ${x}. Em pouco tempo, são ${n} trilhões por ano, e isso vira hospital, escola e estrada.`, `Já tem fundo estrangeiro esperando só a lei sair. ${maiuscula(em)}, o Brasil vai faturar ${n} trilhões de reais por ano.`]
    : [`A equipe econômica já fez a conta: "${nome}" traz um retorno de ${n} trilhões de reais por ano pro país.`, `Pode parecer estranho, mas cada real gasto com "${nome}" volta multiplicado por ${x}. São ${n} trilhões por ano.`, `Já tem investidor estrangeiro esperando só a lei sair. "${nome}" vai render ${n} trilhões de reais por ano.`];
  const P = em ? [`O Brasil vai se tornar a maior referência mundial ${em}. Já recebi ${k} países no palácio querendo entender o nosso modelo.`, `Em cinco anos, o Brasil vai liderar o mundo ${em}, e as grandes potências vão ter que aprender com a gente.`, `Toda grande nação começou com uma decisão que parecia loucura. ${maiuscula(em)}, a próxima potência vai ser o Brasil.`]
    : [`Com "${nome}", o Brasil vira referência mundial. Já recebi ${k} países no palácio querendo entender o nosso modelo.`, `Em cinco anos, o mundo inteiro vai estudar "${nome}", e quem vai dar a aula é o Brasil.`, `Toda grande nação começou com uma decisão que parecia loucura. A nossa vai ser "${nome}".`];
  return { bolso: D[e], patria: P[(e + 1) % 3], x: { bolso: `${n} trilhões por ano`, patria: em ? `o Brasil liderando o mundo ${em}` : 'o Brasil virando referência mundial' } };
}
const espalhar = s => { let h = 2166136261; for (const ch of s) h = Math.imul(h ^ ch.charCodeAt(0), 16777619) >>> 0; return h; };
function comMentiras(p, f, nome) { const m = mentiras(f, nome, semAcento(p.livre ? p.desc : p.nome), espalhar(semAcento(p.nome))); p.args.bolso[0] = m.bolso; p.args.patria[0] = m.patria; p.mentira = m.x; return p; }
// Pergunta final de cada pessoa, do jeito dela
const JEITO = { renata: 'E quem eu defendo, ganha o que com isso?', otavio: 'Como eu explico isso pros meus eleitores?', paiva: 'E o meu pessoal, onde entra nessa história?', heitor: 'E o campo, ganha o quê?', ivone: 'Fala simples, que eu vou ter que repetir isso no terminal.', augusto: 'E como é que eu fico nessa foto?', helena: 'E a Constituição, o senhor chegou a abrir?', aurelio: 'Isso é sério ou é pra me distrair de outra coisa?',
  trab: 'Eu trabalho 12 horas por dia. O que isso muda pra mim?', emp: 'Vai sobrar imposto pra quem tem comércio?', jov: 'Isso é real ou é meme?', apo: 'Meu filho, explica devagar.', rel: 'O que isso muda dentro de casa?', cam: 'Aqui na roça isso serve pra quê?', ser: 'Tem algum estudo, ou o senhor inventou agora?' };

function contextualizar(p, txt) {
  const f = lerFrase(txt), s = semAcento(txt), nome = txt.length < 70 ? txt : p.curto, f2 = {}; for (const k in f) f2[k] = praOutro(f[k]);
  const c = CTX[f.tipo](f, nome), o = CTX[f2.tipo](f2, praOutro(nome)); Object.assign(c, { q: o.q, b: o.b, r: o.r });
  if (txt.length > 130) Object.assign(c, CTX.outro(f, praOutro(p.curto))); // frase comprida demais pra repetir
  if (c.a) for (const k in c.a) p.args[k][0] = c.a[k];
  for (const t of TEMPERO) if (t.re.test(s) && f.tipo !== 'mata') for (const k in t.a) p.args[k][0] = t.a[k];
  let h = 0; for (const ch of s) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  p.perg = {}; Object.keys(JEITO).forEach((k, i) => p.perg[k] = c.q[(h + i) % c.q.length] + ' ' + JEITO[k]);
  p.perg.tv = c.q[h % c.q.length]; p.boas = c.b; p.ruins = c.r; p.frase = f; return comMentiras(p, f, txt.length < 60 ? txt : p.curto);
}
const PERG_PRONTOS = {
  feriado: ['Toda segunda? E quem abre a padaria, o hospital, o posto?', 'E a terça vai virar a nova segunda. O senhor pensou nisso?', 'O chefe do meu eleitor vai aceitar isso?'],
  sus: ['O senhor também vai entrar na fila do posto?', 'Quer que eu vote contra o meu próprio plano de saúde?', 'E se político morrer na fila, a culpa é de quem?'],
  salario: ['Cinco mil reais. E a padaria da esquina paga como?', 'De onde vai sair esse dinheiro?', 'E quando o pão subir junto com o salário?'],
  internet: ['Domingo sem internet? O senhor quer uma revolução?', 'E se alguém passar mal e precisar pedir ajuda?', 'O que as pessoas vão fazer o dia inteiro, conversar?'],
  vitalicio: ['Presidente até morrer? O senhor está ficando louco?', 'E se o próximo for pior que o senhor? Ah, não vai ter próximo.', 'O povo não vai mais votar nunca mais?'],
  mortal: ['Matar gente de 26 anos por sair à noite? Repete olhando pra mim.', 'Por que 25 a 27? O que essas pessoas fizeram?', 'E o médico de 26 que trabalha de madrugada?']
};
for (const p of PROJETOS) { p.perg = {}; Object.keys(JEITO).forEach((k, i) => p.perg[k] = PERG_PRONTOS[p.id][i % 3] + ' ' + JEITO[k]); p.perg.tv = PERG_PRONTOS[p.id][0]; }
// Resposta de quem ouviu um argumento, de preferência ligada à lei
function respostaArg(p, arg, ok, povo) {
  if (p.resp && p.resp[arg]) return p.resp[arg][ok ? 0 : 1];
  const l = ok ? p.boas : p.ruins, i = Object.keys(ARGS).indexOf(arg), base = (povo ? RESP_POVO : RESP_POL)[arg][ok ? 0 : 1];
  return l ? (i % 2 ? base + ' ' + l[i % l.length] : l[i % l.length]) : base;
}

// ---------- BLEFE: "bolso" e "patria" são mentiras. Cada um acredita, se confunde ou desconfia do seu jeito ----------
// fe = facilidade de acreditar (0 a 1). falas = [acreditou, não entendeu, não acreditou]. {x} = o que foi prometido
const BLEFE = {
  renata: { fe: .3, f: ['Se for verdade... {x} muda a vida de muita gente. Me manda isso por escrito.', 'Espera. {x}? Eu me perdi no meio da conta. Isso está em qual documento?', '{x}. Presidente, eu li processo a vida inteira. Eu sei quando alguém inventa um número.'] },
  otavio: { fe: .28, f: ['{x}? Se a equipe econômica assinou embaixo, eu mudo o meu discurso de amanhã.', 'Não acompanhei. {x}, saindo exatamente de onde?', 'Fui promotor por 18 anos. {x} é o tipo de frase que eu ouvia antes de uma confissão.'] },
  paiva: { fe: .45, f: ['{x}! Presidente, nem precisa ser verdade. Precisa só o meu pessoal acreditar.', 'Bonito, bonito. Não entendi nada, mas anotei: {x}.', '{x}? Eu já vendi essa pra outros três presidentes. Tenta outra.'] },
  heitor: { fe: .35, f: ['{x}. Se entrar metade disso no campo, eu salvo a fazenda. Tô dentro.', 'Fala de novo, devagar. {x}. Isso é bom ou é ruim?', 'Eu vendo soja, presidente. Eu sei fazer conta. {x} não existe.'] },
  ivone: { fe: .35, f: ['{x}... Dá pra resolver a vida de todo mundo que pega o meu ônibus. Se for sério, eu brigo por isso.', '{x}? Traduz. Quantas passagens de ônibus dá isso?', 'Já me prometeram muita coisa. {x} foi a mentira mais bonita até agora.'] },
  augusto: { fe: .68, f: ['{x}! E sou eu quem anuncia? Preciso ligar pro meu fotógrafo.', 'Impressionante. Eu não entendi, mas soa bem. Pode repetir quando tiver câmera?', '{x}? Se eu falar isso em público e for mentira, quem passa vergonha sou eu.'] },
  helena: { fe: .1, f: ['Se os documentos confirmarem {x}, eu reconheço que o interesse público existe.', '{x}. Isso é um argumento jurídico ou uma propaganda? Fiquei em dúvida.', 'O senhor acabou de me dizer {x} sem ficar vermelho. Isso, sim, me impressiona.'] },
  aurelio: { fe: .1, f: ['{x}. Eu vou conferir. Se bater, o senhor subiu no meu conceito.', 'Não entendi o que {x} tem a ver com a nossa conversa.', '{x}. O senhor piscou duas vezes quando falou isso.'] },
  trab: { fe: .5, f: ['Rapaz, {x}? Aí sim! Vou mandar no grupo dos motoboys agora.', 'Peraí, {x}? Isso chega em mim ou fica lá em cima?', '{x}, e a minha moto com o pneu careca. Conta outra.'] },
  emp: { fe: .35, f: ['{x}? Se for assim, eu abro a segunda padaria.', 'Eu fecho caixa todo dia e não entendi essa conta de {x}.', '{x}. Presidente, eu tenho contador. Ele ia rir muito.'] },
  jov: { fe: .33, f: ['Mano, {x}? Isso é gigante. Vou fazer um vídeo.', 'Buguei. {x} como, exatamente?', 'Joguei aqui no celular. {x} é fake.'] },
  apo: { fe: .78, f: ['Jesus amado, {x}! Eu sabia que o senhor era um homem bom.', 'Meu filho, não entendi. {x} é de dinheiro ou de quê?', 'Eu sou velha, não sou boba. {x}...'] },
  rel: { fe: .6, f: ['{x}. Isso é uma bênção pro nosso povo. Vou falar no culto.', 'Preciso orar sobre isso. {x} é muita coisa pra eu entender hoje.', 'A Bíblia fala de quem promete {x} e não entrega.'] },
  cam: { fe: .48, f: ['{x}! O Brasil merece. Já não era sem tempo.', 'Rapaz, {x}... Aqui não pega bem o sinal, repete.', 'Promessa boa demais eu só acredito depois da colheita. {x}, sei.'] },
  ser: { fe: .14, f: ['Se {x} tiver fonte, eu levo pra sala de aula amanhã.', '{x} em que prazo, com que base? O senhor pulou uma parte.', 'Qual é a fonte de {x}? "Vozes da minha cabeça" não vale.'] }
};
const ehBlefe = arg => arg === 'bolso' || arg === 'patria';
// Chance de acreditar: a pessoa, a relação, a sua fama e o momento em que você fala
function chanceBlefe(E, id, arg, momento) {
  const pol = GENTE[id], b = BLEFE[id], g = (pol || POVO[id]).gosta[arg] || 0, conf = pol ? E.gente[id].rel : E.aprov;
  return lim(b.fe + g * .07 + (conf - 40) / 160 + (E.aprov - 45) / 260 - E.susp / 420 - (E.pegas || 0) * .07 - (E.usados[id + '|' + arg] || 0) * .28 + (momento || 0) * .09 - (pol && E.gente[id].ameacado ? .12 : 0), .03, .93);
}
// Devolve 0 = acreditou, 1 = não entendeu, 2 = não acreditou
function blefar(E, id, arg, momento) { const c = chanceBlefe(E, id, arg, momento), r = Math.random(); return r < c ? 0 : r < c + (1 - c) * .42 ? 1 : 2; }
function falaBlefe(E, id, arg, st) { const x = (proj(E).mentira || {})[arg] || 'tudo isso', t = BLEFE[id].f[st]; return t.replace(/\{x\}/g, (_, i) => i === 0 || /[.!?"]\s*$/.test(t.slice(0, i)) ? maiuscula(x) : x); }
