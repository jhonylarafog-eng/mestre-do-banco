// CONTEÚDO DO JOGO. Personagens e partidos são fictícios.
const APOIO = { chave: '3d55e711-9fe4-45b0-8022-9e59d4334c67', minutos: 6 };

const ARGS = {
  bolso: 'Dinheiro no bolso', ordem: 'Segurança e ordem', familia: 'Família',
  liberdade: 'Liberdade', justica: 'Justiça social', patria: 'Orgulho do Brasil'
};

// Povo: cada pessoa representa um grupo. gosta = o que mexe com ela (de -1 a 2)
const POVO = {
  trab: { nome: 'Wellington', idade: 38, quem: 'motoboy em Contagem', grupo: 'Trabalhadores', peso: .24, viz: ['jov', 'ser'],
    gosta: { bolso: 2, ordem: 1, familia: 1, liberdade: 0, justica: 1.4, patria: -.5 }, dica: 'Faz conta de tudo. Só acredita no que cabe no fim do mês.',
    cara: { pele: '#8a5a3c', cabelo: 'curto', cor: '#1d1512', roupa: '#d8492f', barba: 1 },
    fala: ['Agora o senhor falou a minha língua.', 'Tá, mas isso paga o conserto da moto?', 'Bonito no palanque. Na rua é outra história.'] },
  emp: { nome: 'Patrícia', idade: 47, quem: 'dona de padaria em Curitiba', grupo: 'Empresários', peso: .08, viz: ['cam', 'rel'],
    gosta: { bolso: 1.4, ordem: 1.2, familia: .3, liberdade: 2, justica: -1, patria: .5 }, dica: 'Quer que o governo atrapalhe menos. Odeia surpresa.',
    cara: { pele: '#f0c9a8', cabelo: 'chanel', cor: '#6b3f23', roupa: '#f3efe6', fem: 1 },
    fala: ['Isso eu consigo defender na associação.', 'Quem paga essa conta? Sou eu, né?', 'Presidente, o senhor já teve um CNPJ?'] },
  jov: { nome: 'Kauã', idade: 22, quem: 'estudante em Salvador', grupo: 'Jovens', peso: .18, viz: ['trab', 'ser'],
    gosta: { bolso: 1, ordem: -.8, familia: 0, liberdade: 2, justica: 1.7, patria: -.5 }, dica: 'Desconfia de discurso velho. Se cheirar a ordem, ele sai.',
    cara: { pele: '#6d4229', cabelo: 'cacheado', cor: '#17100d', roupa: '#f7c325' },
    fala: ['Pior que faz sentido. Vou postar.', 'Sei não. Tá com cara de propaganda.', 'Meu avô fala igualzinho o senhor.'] },
  apo: { nome: 'Dona Cida', idade: 71, quem: 'aposentada em Bauru', grupo: 'Aposentados', peso: .16, viz: ['rel', 'cam'],
    gosta: { bolso: 1.3, ordem: 2, familia: 1.5, liberdade: -.5, justica: .5, patria: .8 }, dica: 'Assiste jornal o dia inteiro e tem medo de sair à noite.',
    cara: { pele: '#e2b48d', cabelo: 'coque', cor: '#d9d6d0', roupa: '#7c5aa6', fem: 1, oculos: 1 },
    fala: ['Deus te ouça, meu filho.', 'Já ouvi isso em 1989.', 'O senhor devia ter vergonha.'] },
  rel: { nome: 'Josué', idade: 55, quem: 'líder de igreja em Belém', grupo: 'Religiosos', peso: .16, viz: ['apo', 'trab'],
    gosta: { bolso: .3, ordem: 1, familia: 2, liberdade: .4, justica: 1.2, patria: .6 }, dica: 'Pergunta sempre o que muda dentro de casa.',
    cara: { pele: '#a66f4a', cabelo: 'curto', cor: '#3a2a22', roupa: '#2f4f7a', gravata: '#d9a441' },
    fala: ['Vou levar essa palavra pra comunidade.', 'Preciso pensar com calma.', 'Isso não entra na minha casa.'] },
  cam: { nome: 'Seu Valdir', idade: 60, quem: 'produtor rural em Goiás', grupo: 'Campo', peso: .10, viz: ['emp', 'apo'],
    gosta: { bolso: 1.4, ordem: 1.4, familia: 1, liberdade: 1.3, justica: -.6, patria: 1.8 }, dica: 'Levanta às 4h. Tem orgulho do que o país produz.',
    cara: { pele: '#c98f63', cabelo: 'chapeu', cor: '#8d8478', roupa: '#4b7f9e', barba: 1 },
    fala: ['Isso aí eu assino embaixo.', 'Brasília promete muito e chove pouco.', 'Quem inventou isso nunca pisou na roça.'] },
  ser: { nome: 'Simone', idade: 43, quem: 'professora em Fortaleza', grupo: 'Servidores', peso: .08, viz: ['jov', 'trab'],
    gosta: { bolso: 1, ordem: .2, familia: .5, liberdade: .8, justica: 2, patria: 0 }, dica: 'Lê o projeto inteiro antes de responder.',
    cara: { pele: '#b57c55', cabelo: 'longo', cor: '#2a1914', roupa: '#1f8a70', fem: 1, oculos: 1 },
    fala: ['Finalmente um argumento de verdade.', 'Cadê o estudo que prova isso?', 'Eu daria zero nessa redação.'] }
};

// Projetos. args: [texto, credibilidade]; apoio: ponto de partida de cada grupo; base: simpatia de cada político
const PROJETOS = [
  { id: 'feriado', trava: 8, dif: 1, pts: 100, inc: 10, nome: 'Toda segunda-feira vira feriado', curto: 'Fim da segunda-feira',
    desc: 'O fim de semana passa a ter três dias, pra sempre.',
    apoio: { trab: 58, emp: 8, jov: 66, apo: 34, rel: 40, cam: 16, ser: 60 },
    base: { renata: 46, otavio: 20, paiva: 34, heitor: 10, ivone: 60, augusto: 32 },
    args: { bolso: ['Descansado, você rende em 4 dias o que hoje rende em 5.', .7], ordem: ['Segunda é o dia em que o brasileiro mais briga no trânsito.', .6], familia: ['É mais um dia pra almoçar com quem você ama.', 1.4], liberdade: ['Sua segunda-feira é sua, não do seu chefe.', 1], justica: ['Rico já emenda a segunda. Agora é a sua vez.', 1.2], patria: ['Nenhum país teve coragem. O Brasil vai liderar.', .7] },
    nomes: [['Lei do Descanso Nacional', { apo: 5, rel: 6 }], ['Programa Brasil Produtivo', { emp: 12, cam: 8, jov: -4 }], ['Lei Sextou Duas Vezes', { jov: 10, trab: 6, apo: -6 }]],
    fim: 'Na primeira segunda livre, o país dormiu até tarde. Na terça, todo mundo pediu pra terça virar feriado também.' },
  { id: 'sus', trava: 18, dif: 2, pts: 250, inc: 38, nome: 'Político só pode usar SUS e escola pública', curto: 'Político no SUS',
    desc: 'Vale pra deputado, ministro, presidente e pra família de todos eles.',
    apoio: { trab: 74, emp: 48, jov: 72, apo: 66, rel: 60, cam: 52, ser: 70 },
    base: { renata: 40, otavio: 14, paiva: 0, heitor: 4, ivone: 46, augusto: 2 },
    args: { bolso: ['Acaba com o plano de saúde de luxo pago por você.', 1.3], ordem: ['Quem faz a regra tem que viver com ela.', 1], familia: ['O filho do ministro vai sentar do lado do seu.', 1], liberdade: ['Político perde regalia, você não perde nada.', .8], justica: ['Se eles entrarem na fila, a fila anda.', 1.5], patria: ['Vai ser o serviço público mais fiscalizado do mundo.', .9] },
    nomes: [['Lei da Mesma Fila', { trab: 6, ser: 6, jov: 5 }], ['Lei do Exemplo', { rel: 8, apo: 7 }], ['Pacote Fim da Mordomia', { emp: 10, cam: 9 }]],
    fim: 'Em 40 dias, 312 deputados descobriram onde fica o posto de saúde. Em 60, o posto ganhou ar-condicionado.' },
  { id: 'salario', trava: 24, dif: 3, pts: 500, inc: 26, nome: 'Salário mínimo de R$ 5.000', curto: 'Mínimo de R$ 5.000',
    desc: 'Vale a partir do mês que vem. Ninguém calculou de onde sai o dinheiro.',
    apoio: { trab: 72, emp: 0, jov: 64, apo: 56, rel: 48, cam: 6, ser: 50 },
    base: { renata: 42, otavio: 0, paiva: 16, heitor: 0, ivone: 62, augusto: 12 },
    args: { bolso: ['Com dinheiro na mão, o povo compra e a loja vende.', 1.3], ordem: ['Barriga cheia é a melhor política de segurança.', .9], familia: ['Pai e mãe vão poder largar o segundo emprego.', 1.3], liberdade: ['Livre é quem não deve pro cartão.', .8], justica: ['Quem levanta o país merece viver nele.', 1.5], patria: ['Vamos ter salário de primeiro mundo.', .7] },
    nomes: [['Lei da Mesa Cheia', { rel: 8, apo: 6 }], ['Plano de Consumo Nacional', { emp: 12, cam: 8, jov: -3 }], ['Lei do Salário Digno', { trab: 5, ser: 8, jov: 5 }]],
    fim: 'O país fez a maior festa da história. Na semana seguinte, o pão francês amanheceu a R$ 6 cada.' },
  { id: 'internet', trava: 18, dif: 4, pts: 900, inc: 60, nome: 'Internet desligada todo domingo', curto: 'Domingo sem internet',
    desc: 'Da meia-noite de sábado à meia-noite de domingo, o Brasil sai do ar.',
    apoio: { trab: 12, emp: 6, jov: 2, apo: 44, rel: 42, cam: 26, ser: 18 },
    base: { renata: 4, otavio: 24, paiva: 14, heitor: 20, ivone: 14, augusto: 12 },
    args: { bolso: ['Um dia sem anúncio é um dia sem parcela nova.', .9], ordem: ['Golpista de WhatsApp também folga no domingo.', 1.2], familia: ['Seu filho vai olhar na sua cara durante o almoço.', 1.5], liberdade: ['É o único dia em que ninguém te cobra resposta.', .9], justica: ['Motorista e entregador de app vão ter folga de verdade.', 1.1], patria: ['O brasileiro vai redescobrir o Brasil.', .8] },
    nomes: [['Domingo em Família', { rel: 10, apo: 8 }], ['Lei Anti-Golpe Digital', { apo: 7, emp: 9, cam: 6 }], ['Direito à Desconexão', { jov: 10, ser: 9, trab: 5 }]],
    fim: 'No primeiro domingo, 40 milhões de pessoas descobriram o nome do vizinho. As outras ficaram olhando pro roteador.' },
  { id: 'vitalicio', trava: 3, dif: 5, pts: 1500, inc: 86, nome: 'Presidente até morrer', curto: 'Mandato vitalício',
    desc: 'Acaba a eleição pra presidente. O cargo é seu enquanto você respirar.',
    apoio: { trab: 10, emp: 8, jov: 4, apo: 14, rel: 12, cam: 14, ser: 4 },
    base: { renata: -20, otavio: -16, paiva: 12, heitor: -2, ivone: -12, augusto: -8 },
    args: { bolso: ['Eleição custa bilhões. Imagina esse dinheiro no seu bairro.', 1.2], ordem: ['Sem eleição, acabou a briga política no país.', 1.2], familia: ['Nunca mais vai ter tio brigando no Natal.', 1.3], liberdade: ['Você fica livre da obrigação de votar.', .7], justica: ['Só quem não tem pressa consegue terminar o que começou.', .8], patria: ['País grande se constrói com plano de 50 anos.', 1.1] },
    nomes: [['Lei da Paz no Natal', { rel: 9, apo: 9 }], ['Programa Economia Eleitoral', { emp: 11, trab: 7, cam: 7 }], ['Plano Brasil 2076', { cam: 8, ser: 6, jov: 5 }]],
    fim: 'Você ganhou o cargo pra sempre. Descobriu no terceiro dia que as reuniões também são pra sempre.' },
  { id: 'mortal', trava: -8, dif: 6, pts: 3000, inc: 98, nome: 'Pena de morte pra quem tem de 25 a 27 anos e sai depois das 22h', curto: 'Toque de recolher mortal',
    desc: 'Um absurdo completo. Não tem motivo, não tem estudo, não tem defesa.',
    apoio: { trab: 3, emp: 2, jov: 0, apo: 9, rel: 2, cam: 6, ser: 0 },
    base: { renata: -40, otavio: -34, paiva: -4, heitor: -16, ivone: -34, augusto: -20 },
    args: { bolso: ['Ninguém de 26 vai gastar o salário em balada.', .8], ordem: ['Se ninguém sair, ninguém morre. É uma lei que torce pra não ser usada.', 1.2], familia: ['Seu filho de 26 finalmente vai dormir em casa.', 1.2], liberdade: ['Das 5h às 22h, a liberdade é total.', .7], justica: ['Rico ou pobre, todo mundo de 26 vai ser tratado igual.', .9], patria: ['Nenhum outro país fez isso. Nem perguntaram por quê.', .8] },
    nomes: [['Lei da Noite Segura', { apo: 12, rel: 7, cam: 6 }], ['Programa Volta pra Casa', { rel: 12, trab: 7 }], ['Marco do Sono Jovem', { ser: 9, jov: 8, emp: 7 }]],
    fim: 'Às 22h do primeiro dia, as ruas ficaram mudas. No dia seguinte, 9 milhões de pessoas juraram que tinham 28. Você conseguiu, e ninguém consegue te olhar nos olhos.' }
];

const VIAS = {
  pl: { nome: 'Projeto de lei', prazo: 12, precisa: 0, inc: 0, mult: 1, desc: 'O caminho normal. Precisa de mais "sim" do que "não", com 257 deputados na sessão.' },
  mp: { nome: 'Medida provisória', prazo: 8, precisa: 0, inc: 6, mult: 1.4, desc: 'Já vale hoje e ninguém consegue engavetar, mas você tem só 8 semanas.' },
  pec: { nome: 'Emenda à Constituição', prazo: 12, precisa: 308, inc: -16, mult: 1.35, desc: 'Precisa de 308 votos. É a mais difícil no Congresso e a mais difícil de o STF derrubar.' },
  dec: { nome: 'Decreto na marra', prazo: 12, precisa: 0, inc: 22, mult: 1.25, desc: 'Você assina sozinho. O STF tem que segurar, e a Câmara não pode ter 257 contra você.' }
};

// Políticos. abre = o que a pessoa acha do SEU projeto ({p}). cenas = dois jantares.
// opção = [intenção, fala, resposta, relação, suspeita]
const GENTE = {
  renata: { nome: 'Renata Vasques', nervo: 46, vitima: 'a mãe dela', idade: 44, cargo: 'Deputada', partido: 'Movimento Progressista', votos: 62, rel: 24, grupo: 'jov', amigo: 'otavio',
    cara: { pele: '#c08a62', cabelo: 'cacheado', cor: '#2b1a14', roupa: '#0f7a6c', fem: 1 },
    bio: 'Foi defensora pública no Recife por 15 anos. Entrou na política por causa de um caso que perdeu. Luta por direitos LGBT e trabalhistas.',
    laco: 'Augusto Lacerda segura a lei dela na gaveta. Ela anda conversando com alguém da oposição.',
    quer: 'Quer aprovar uma lei que dá cadeia pra quem agride pessoas LGBT. Augusto Lacerda nunca deixou votar.',
    segredo: ['Ela e Otávio Brandt trocam votos escondido. Se a base dela descobrir, acabou.', 'Assinou sem ler um documento que deu R$ 12 milhões a uma empreiteira.'],
    gosta: { justica: 2, liberdade: 1.6, bolso: .5, familia: .2, ordem: -1, patria: -.4 },
    acordo: { t: 'Obrigar a Câmara a votar a lei dela', custo: 2, f: 22, p: { otavio: 3, augusto: -7 }, r: 'Ela lê a pauta duas vezes pra ter certeza. "Seis anos, presidente. Seis anos. Conta com os meus 62 votos no que eu puder."' }, hon: ['grava'],
    abre: { contra: 'Li o seu projeto, "{p}". Vou ser direta: do jeito que está, eu voto contra e levo 62 comigo. Mas aceitei jantar porque quero ouvir da sua boca. Por que isso?', meio: 'Li o seu projeto, "{p}". Tem parte que eu gosto e parte que me preocupa. Antes de decidir o voto, quero entender o que o senhor quer de verdade.', favor: 'Li o seu projeto, "{p}". Eu até gosto da ideia. Só não confio ainda em quem está propondo. Me convence.' },
    cenas: [{ onde: 'Jantar no palácio. Ela chegou sozinha, com o projeto impresso e cheio de marcações.', b: [
      [null, [['Ser sincero', 'Porque eu prometi, e quero cumprir. Me fala o que está errado no texto.', 'Ela abre as folhas na mesa. "Página 3. Pega uma caneta." Vocês passam 20 minutos corrigindo juntos.', 11, 0], ['Elogiar', 'A senhora é a deputada mais inteligente dessa casa. Sei que vai entender.', '"Elogio eu recebo na internet, presidente. Aqui eu vim buscar resposta."', -6, 0], ['Pressionar', 'Porque eu sou o presidente e o país me escolheu.', '"O país me escolheu também. Quer comparar?"', -9, 0]]],
      ['Sabe por que eu larguei a defensoria? Um menino de 19 anos, o Daniel. Apanhou na saída do trabalho porque estava de mão dada com o namorado. Perdeu a visão de um olho.', [['Perguntar mais', 'E quem fez isso com ele?', '"Pagou três cestas básicas e foi pra casa. A lei não tinha um crime com esse nome." Ela respira fundo.', 12, 0], ['Se comparar', 'Eu também já sofri muito na vida, deputada.', 'Ela te olha por alguns segundos. "Eu estava falando do Daniel."', -10, 0], ['Mudar de assunto', 'Que triste. Mas voltando ao meu projeto...', '"Claro. O seu projeto." Ela fecha a pasta.', -8, 0]]],
      ['Eu escrevi uma lei pra isso não acontecer de novo. Está há 6 anos na gaveta do Augusto Lacerda. Todo presidente que senta aqui me promete tirar de lá. O que o senhor me diz?', [['Prometer', 'Pode deixar, vou resolver isso.', '"Foi com essas palavras que o último me respondeu."', -4, 0], ['Propor', 'Não vou prometer hoje. Vou falar com o Augusto e te trago a data por escrito.', 'Ela anota a sua frase num guardanapo e guarda. "Se vier a data, a gente conversa de outro jeito."', 13, 0], ['Negociar', 'Se eu tirar a lei da gaveta, eu tenho os seus 62 votos?', '"Pelo menos não fingiu. Tira de lá primeiro, e depois a gente faz conta."', 5, 0]]]] },
    { onde: 'Um bar pequeno, longe do Congresso. Foi ela quem escolheu o lugar.', b: [
      ['O Daniel me mandou mensagem hoje. Quer saber se a lei vai sair. O que eu respondo pra ele, presidente?', [['Ser sincero', 'Que ainda não saiu, e que eu estou te devendo.', 'Ela digita exatamente isso, vira a tela pra você e envia. "Agora são duas testemunhas."', 13, 0], ['Enrolar', 'Diz que está bem encaminhado.', '"Eu passei 15 anos ouvindo \'bem encaminhado\' de quem não fez nada."', -8, 0], ['Usar o caso', 'Traz ele aqui, a gente grava um vídeo juntos.', '"Ele não é cenário, presidente."', -11, 0]]],
      ['Vou te contar uma coisa que quase ninguém sabe. Tem gente do outro lado que me ajuda. Gente que me xinga na tribuna de manhã e me liga de noite.', [['Respeitar', 'Não precisa me dizer quem é. Só me diz se posso ajudar.', 'Ela sorri de verdade. "Era um teste. O senhor passou."', 14, 0], ['Insistir', 'Quem é? Fala o nome.', 'O rosto dela fecha. "Eu falei demais."', -9, 2], ['Brincar', 'Político com duas caras? Que novidade.', '"Duas caras é uma coisa. Duas vidas pra proteger é outra."', -3, 0]]]] }],
    perfil: 'Já defendeu muita gente ameaçada e sabe o que fazer. Mas se mexerem com quem ela ama, trava.', labia: { desculpa: 2, negar: -2, agrado: 1, firme: -1 },
    choque: 'Ela fica branca. Abre a boca, não sai nada. Pega a bolsa com a mão tremendo e vai embora sem olhar pra trás.', pos: 'O senhor me ameaçou. Eu não durmo desde aquele dia. Eu só vim porque preciso saber se eu estou sentada com o presidente ou com um louco.',
    vem: { cede: 'Renata te liga de madrugada, com a voz baixa. "Eu voto. Os 62 votam. Só não encosta em ninguém da minha casa."', some: 'Renata não apareceu na Câmara, não atende o telefone, e o apartamento dela está vazio.', denuncia: 'Renata subiu na tribuna com a voz firme: "O presidente da República me ameaçou. Eu tenho dia, hora e lugar."' }, familia: 'a mãe, que mora no Recife' },

  otavio: { nome: 'Otávio Brandt', nervo: 84, vitima: 'o irmão dele', idade: 51, cargo: 'Deputado', partido: 'Partido Conservador Nacional', votos: 71, rel: 22, grupo: 'rel', amigo: 'aurelio',
    cara: { pele: '#efc6a3', cabelo: 'lado', cor: '#8b8178', roupa: '#22304f', gravata: '#b23a32' },
    bio: 'Foi promotor em Santa Catarina e prendeu chefes de facção. Defende família, segurança e menos imposto. É o líder da oposição a você.',
    laco: 'Admira o delegado Aurélio Dantas: os dois perseguem a mesma facção.',
    quer: 'Quer uma lei mais dura contra facção e proteção de verdade pra testemunha. Perdeu uma por falta disso.',
    segredo: ['Ele e Renata Vasques trocam votos escondido. Se a base dele descobrir, acabou.', 'Quando era promotor, engavetou o processo de um amigo de infância.'],
    gosta: { ordem: 2, familia: 1.7, patria: 1, bolso: .6, liberdade: .8, justica: -.9 },
    acordo: { t: 'Mandar a lei contra facção com urgência', custo: 2, f: 20, p: { aurelio: 7, renata: -3 }, r: '"Por dona Lúcia", ele diz, e aperta a sua mão. "Continuo na oposição. Mas hoje o senhor me surpreendeu."' }, hon: ['guarda'],
    abre: { contra: 'Presidente, eu sou da oposição e não vou fingir: o seu "{p}" vai apanhar de mim na tribuna amanhã às 9h. Vim avisar pessoalmente, porque fui criado assim.', meio: 'Presidente, sou da oposição, mas não sou cego. O seu "{p}" tem coisa que dá pra discutir. O problema é que eu não confio no senhor.', favor: 'Presidente, isso vai soar estranho vindo da oposição: eu não acho o seu "{p}" uma má ideia. Só preciso explicar isso pros meus eleitores.' },
    cenas: [{ onde: 'Jantar no palácio. Ele chegou 10 minutos antes e recusou o vinho.', b: [
      [null, [['Respeitar', 'Obrigado pela franqueza. Me fala o seu principal ponto contra mim. Quero responder aqui, não na TV.', 'Ele afrouxa a gravata. "Isso é raro nessa casa. Tá bom, vamos lá." A conversa dura uma hora.', 11, 0], ['Provocar', 'Pode falar à vontade. Ninguém assiste a TV Câmara.', '"Setenta e um deputados assistem, presidente."', -7, 0], ['Pedir favor', 'Não dá pra pegar mais leve comigo amanhã?', '"Eu não pego leve por causa de jantar."', -6, 1]]],
      ['Quando eu era promotor, tive uma testemunha, a dona Lúcia. Vendia bolo na rua. Ela viu um chefe de facção matar um rapaz e teve coragem de contar. Mataram ela na véspera do julgamento.', [['Perguntar mais', 'Ela não tinha proteção?', '"Tinha um carro da polícia que passava uma vez por noite. Uma vez." Ele olha pro prato. "Eu que pedi pra ela falar."', 13, 0], ['Culpar', 'Isso foi falha do senhor, então.', 'Ele não levanta a voz. "Foi. Eu sei disso todo dia. O senhor não precisava dizer."', -13, 0], ['Discursar', 'No meu governo a segurança melhorou 14%.', '"Dona Lúcia não é 14%."', -8, 0]]],
      ['A mesma facção hoje manda na fronteira. Eu tenho uma lei pronta contra ela, com proteção de verdade pra testemunha. O seu governo diz que é "pauta da oposição" e não vota.', [['Reconhecer', 'Então o erro é nosso. Me manda o texto amanhã.', '"Às 7h está na sua mesa." Pela primeira vez ele parece aliviado.', 13, 0], ['Barganhar', 'Voto na sua se o senhor votar na minha.', '"Eu não troco a dona Lúcia por voto. Mas se o senhor fizer o certo, eu lembro."', 3, 0], ['Desviar', 'Isso é assunto pro ministro da Justiça.', '"Foi o que ele me disse sobre o senhor."', -7, 0]]]] },
    { onde: 'O gabinete dele, tarde da noite. Tem uma foto de uma senhora vendendo bolo na parede.', b: [
      ['Meus eleitores acham que eu devia te odiar. Se me virem aqui, dizem que me vendi. Me dá um motivo pra correr esse risco.', [['Dar garantia', 'Eu escrevo e assino o que o meu governo não vai mexer na pauta de vocês.', '"Escrito e assinado eu consigo defender." Ele puxa uma folha.', 13, 0], ['Atacar', 'Seus eleitores são uns radicais.', '"São pais e mães com medo. O senhor devia tentar conhecer alguns."', -11, 0], ['Elogiar', 'Porque o senhor é diferente deles.', '"Eu sou igualzinho a eles. Esse é o ponto."', -5, 0]]],
      ['Posso perguntar uma coisa? O senhor já fez algo que os seus eleitores não perdoariam, mas que era o certo?', [['Confessar', 'Já. E escondi, porque tive vergonha de explicar.', 'Ele demora. "Então a gente se entende mais do que eu gostaria."', 14, 0], ['Negar', 'Nunca. Eu não tenho nada pra esconder.', '"Todo mundo tem." Ele encerra o assunto.', -5, 0], ['Investigar', 'Por quê? O senhor já?', 'Ele olha pra porta antes de responder. "Tá tarde, presidente."', -2, 0]]]] }],
    perfil: 'Já foi ameaçado por facção e não treme. Ele vai é juntar prova.', labia: { desculpa: 1, negar: -2, agrado: -1, firme: 0 },
    choque: 'Ele não se mexe. Só pergunta, bem devagar: "O senhor quer repetir isso?" Depois se levanta e abotoa o paletó.', pos: 'Eu já fui ameaçado por gente que matava de verdade, presidente. Nunca imaginei ouvir a mesma frase nesta sala. O que aconteceu com o senhor?',
    vem: { semmedo: 'Otávio Brandt trocou o número do telefone, reforçou a porta de casa e votou contra você em três comissões. Não falou nada a ninguém. Só parou de te cumprimentar.', finge: 'Otávio te manda uma mensagem curta: "Pensei melhor. Pode contar comigo." Foi rápido. Talvez rápido demais.', denuncia: 'Otávio Brandt protocolou uma denúncia de 14 páginas e leu tudo na tribuna, sem gritar uma vez.', contra: 'Otávio Brandt pede cinco minutos e coloca uma pasta na sua mesa. "O senhor tem o meu segredo. Eu passei a semana procurando o seu. Achei."' }, familia: 'a esposa e as duas filhas' },

  paiva: { nome: 'Sérgio Paiva', nervo: 60, vitima: 'o filho mais velho dele', idade: 63, cargo: 'Deputado', partido: 'Bloco Democrático de Centro', votos: 118, rel: 36, grupo: 'emp', amigo: 'heitor',
    cara: { pele: '#d9a57f', cabelo: 'calvo', cor: '#b9b2a8', roupa: '#4a4038', gravata: '#d9a441', oculos: 1 },
    bio: 'Nove mandatos. Manda no maior bloco da Câmara e já apoiou seis presidentes. Nunca diz não: diz "vamos ver".',
    laco: 'É rival de Augusto Lacerda: os dois querem a presidência da Câmara. Joga truco com Heitor Camargo.',
    quer: 'Quer o Ministério das Cidades. Diz que é pra consertar ponte. Não é só pra isso.',
    segredo: ['Tem um sítio de R$ 9 milhões no nome do motorista.', 'Já combinou com a oposição de te abandonar se você cair nas pesquisas.'],
    gosta: { bolso: 1.7, ordem: .4, familia: .6, liberdade: .4, justica: .1, patria: .3 },
    acordo: { t: 'Entregar a ele o Ministério das Cidades', custo: 8, f: 26, aprov: -5, p: { augusto: -9 }, r: '"Presidente, eu sempre acreditei no seu projeto." Ele já está ligando pra encomendar a placa da porta.' }, hon: ['aceita'],
    abre: { contra: 'Presidente, o meu pessoal leu o seu "{p}" e ficou com dor de barriga. Hoje são 118 votos contra. Mas hoje é hoje, né? Amanhã a gente vê.', meio: 'Presidente, sobre o seu "{p}": o meu pessoal está dividido. Metade não leu, a outra metade quer saber o que ganha com isso.', favor: 'Presidente, o seu "{p}" é popular, e eu gosto do que é popular. Agora, gostar é uma coisa. Votar é outra.' },
    cenas: [{ onde: 'Jantar no palácio. Ele conhece os garçons pelo nome e pediu "o de sempre".', b: [
      [null, [['Ir direto', 'Então vamos falar claro. O que faz esses 118 mudarem?', 'Ele ri e enche a sua taça. "Olha só, um que não perde tempo. Gostei do senhor."', 11, 0], ['Dar lição', 'Deputado, voto devia ser por convicção.', '"Devia. Eu também devia ter cabelo." Ele olha o cardápio.', -8, 0], ['Implorar', 'Paiva, eu preciso muito de você. Sem você, eu perco.', '"Eu sei." Os olhos dele brilham. O preço acabou de subir.', 2, 0]]],
      ['Todo mundo me chama de vendido. Sabe de onde eu vim? Riachinho, 4 mil habitantes. A ponte caiu quando eu tinha 11 anos. Meu irmão estava nela. Pediram ajuda por carta pra Brasília. Nunca responderam.', [['Perguntar mais', 'E quem consertou a ponte?', '"Eu. Trinta anos depois, trocando um voto. Aprendi que carta ninguém lê. Voto, todo mundo lê."', 12, 0], ['Duvidar', 'Bonita história. O senhor conta pra todo presidente?', 'O sorriso dele some. "Contei pra seis. O senhor é o primeiro que perguntou isso."', -10, 0], ['Consolar', 'Sinto muito pelo seu irmão, Paiva.', 'Ele mexe no gelo do copo. "Obrigado. O nome dele era Zeca."', 9, 0]]],
      ['Tem 312 pontes caindo no país. Quem cuida disso é o Ministério das Cidades. Eu não estou pedindo nada, presidente. Estou só contando.', [['Entender', 'E o senhor conhece alguém bom pra esse ministério.', '"Que coincidência o senhor perguntar!" Ele tira um cartão do bolso.', 10, 1], ['Recusar', 'Ministério não é moeda de troca.', '"Claro que não. É por isso que eu não pedi." Ele chama o motorista.', -7, 0], ['Enrolar', 'Vamos ver.', 'Ele gargalha. "Essa frase é minha!" Mas anotou.', 3, 0]]]] },
    { onde: 'Uma mesa de truco na casa dele. Heitor Camargo acabou de sair.', b: [
      ['Vou te dar um conselho de graça, que é coisa rara. O Augusto Lacerda não é seu amigo. Ele só pauta o que dá foto pra ele. Entre ele e eu, um dia o senhor vai ter que escolher.', [['Ouvir', 'E o que eu ganho escolhendo o senhor?', '"Cento e dezoito votos e alguém que atende o telefone às 3 da manhã." Ele embaralha as cartas.', 12, 0], ['Ficar neutro', 'Eu me dou bem com os dois.', '"Isso dura até a primeira votação."', 1, 0], ['Defender', 'O Augusto sempre foi correto comigo.', '"Então pede os votos pra ele. São 40."', -9, 0]]],
      ['Seis presidentes sentaram nessa cadeira. Três caíram. Sabe o que os três tinham em comum? Pararam de me ligar.', [['Entender o recado', 'Então me passa o número que o senhor atende sempre.', 'Ele escreve num papelzinho e te entrega como se fosse uma joia.', 13, 0], ['Confrontar', 'Isso é uma ameaça, Paiva?', '"Isso é estatística, presidente."', -4, 0], ['Desdenhar', 'Eu não vou cair.', '"Os três falaram isso também."', -6, 0]]]] }],
    perfil: 'Sobreviveu a seis presidentes. Ameaça vazia ele devolve. Só respeita prova.', labia: { desculpa: 0, negar: 1, agrado: 2, firme: -1 },
    choque: 'Ele para com o garfo no ar. Olha pra você. Olha pro garçom. E limpa a boca com o guardanapo, bem devagar.', pos: 'Presidente, em 36 anos de Brasília já me ofereceram de tudo. Ameaça assim, na cara, foi a primeira vez. O senhor está bem da cabeça?',
    vem: { denuncia: 'Paiva reuniu os 118 deputados dele, todos de pé, e falou baixo no microfone: "Em 36 anos, nunca precisei contar uma coisa dessas. O presidente me ameaçou."', cede: 'Paiva aparece sem avisar, suado, sem o sorriso. "O sítio fica entre nós. E os 118 são seus. Combinado?"', finge: 'Paiva te abraça no corredor, na frente de todo mundo. "Tamo junto, presidente!" Ele nunca abraça ninguém.', contra: 'Paiva pede um café e fecha a porta. "O senhor sabe uma coisa de mim? Eu sei quatro do senhor. Vamos conversar como adultos."' }, familia: 'a neta, que estuda em Brasília' },

  heitor: { nome: 'Heitor Camargo', nervo: 78, vitima: 'o filho dele', idade: 58, cargo: 'Deputado', partido: 'Frente do Campo', votos: 94, rel: 26, grupo: 'cam', amigo: 'paiva',
    cara: { pele: '#d79c72', cabelo: 'curto', cor: '#6e5b49', roupa: '#7a4a2a', barba: 1 },
    bio: 'Produtor no Mato Grosso, como o pai e o avô. Manda na bancada do campo. Fala pouco e não esquece desfeita.',
    laco: 'Joga truco com Sérgio Paiva. Deve dinheiro pra gente da oposição.',
    quer: 'Quer uma ferrovia pra levar a safra. Sem ela, vai perder a fazenda da família.',
    segredo: ['Parte da fazenda dele invadiu 400 hectares de área protegida.', 'Está quebrado: deve R$ 30 milhões pro sogro, que é da oposição.'],
    gosta: { bolso: 1.5, patria: 1.7, liberdade: 1.3, ordem: 1, familia: 1, justica: -1 },
    acordo: { t: 'Autorizar a ferrovia do Centro-Oeste', custo: 7, f: 24, g: { cam: 7, ser: -3 }, r: 'Ele aperta a sua mão por tempo demais, com os olhos molhados. "Meu pai morreu esperando esse trilho. Os 94 são seus."' }, hon: ['aceita', 'guarda'],
    abre: { contra: 'Eu acordei às 4 da manhã pra estar aqui, então vou direto. Esse seu "{p}" não ajuda ninguém que eu conheço. São 94 votos contra. O senhor quer o quê comigo?', meio: 'Eu acordei às 4 da manhã pra estar aqui, então vou direto. Esse "{p}" não me incomoda, mas também não me ajuda. O que o senhor quer?', favor: 'Eu acordei às 4 da manhã pra estar aqui, então vou direto. Gostei desse "{p}". Mas gostar não enche silo. O que mais o senhor tem?' },
    cenas: [{ onde: 'Jantar no palácio. Ele veio de bota e deixou o chapéu na cadeira do lado.', b: [
      [null, [['Ir direto', 'Quero os 94 votos. E quero saber o que o campo precisa.', 'Ele mastiga, engole e concorda. "Pergunta certa. Demorou, mas veio."', 11, 0], ['Enrolar', 'Primeiro vamos nos conhecer melhor.', '"Eu te conheço da televisão. Não gostei do que vi."', -7, 0], ['Discursar', 'Quero um Brasil melhor pra todos.', '"Isso não é resposta. Isso é propaganda."', -8, 0]]],
      ['Ano passado perdi 30% da soja. Não foi praga nem seca. Foi estrada. Caminhão atolado 11 dias, e a carga apodrecendo em cima. Meu filho viu aquilo, pegou a mala e foi embora. Falou que não queria aquela vida.', [['Perguntar mais', 'E vocês ainda se falam?', 'Ele vira o copo. "No Natal. Ele trabalha com computador." Silêncio. "Ele tinha razão, sabe?"', 13, 0], ['Culpar outro', 'Isso é culpa do governo anterior.', '"A soja não quis saber de quem era a culpa."', -7, 0], ['Minimizar', 'Todo negócio tem prejuízo, deputado.', 'Ele coloca o chapéu. Depois tira. "Quase fui embora agora."', -11, 0]]],
      ['O meu pai passou 20 anos pedindo uma ferrovia. Um trilho, presidente. Com ele, ninguém perde safra. Morreu sem ver. Todo governo tira foto com a maquete.', [['Se comprometer', 'Eu não quero foto com maquete. Quero saber quanto custa e onde começa.', 'Ele puxa um mapa dobrado do bolso, gasto de tanto abrir. "Começa aqui."', 14, 0], ['Prometer', 'No meu governo sai!', '"O último falou igual. Até o tom foi o mesmo."', -4, 0], ['Barganhar', 'Trilho em troca de 94 votos.', '"Seco assim?" Ele quase sorri. "Pelo menos é sincero."', 6, 0]]]] },
    { onde: 'Um churrasco no fundo da casa dele. Só vocês dois e o cachorro.', b: [
      ['Vou ser franco. Se eu não tiver uma safra boa este ano, perco a fazenda. Três gerações. Meu avô está enterrado lá.', [['Ajudar', 'Quem mais sabe disso?', '"Minha mulher. E agora o senhor." Ele vira a carne. "Não me faz me arrepender."', 13, 0], ['Aproveitar', 'Então o senhor precisa de mim mais do que eu do senhor.', 'Ele larga o garfo do churrasco. "Boa noite, presidente."', -14, 0], ['Aconselhar', 'Já pensou em vender uma parte?', '"Vender meu avô junto?"', -7, 0]]],
      ['Palavra de político vale menos que nota de três reais. Era o que o meu pai dizia. O senhor vai fazer o velho ter razão?', [['Dar prazo', 'Me dá até sexta. Se eu não trouxer nada, o senhor vota contra e ainda fala mal de mim.', '"Sexta." Ele cospe na mão e estende. Você aperta.', 13, 0], ['Se ofender', 'Eu não sou político, sou diferente.', '"Político é o que mais fala isso."', -6, 0], ['Brincar', 'Nota de três? Com a inflação, já vale mais.', 'Ele ri tão alto que o cachorro late. "Essa foi boa."', 8, 0]]]] }],
    perfil: 'Não tem medo de homem nenhum. Tem medo é de perder a terra.', labia: { desculpa: 2, negar: -1, agrado: 1, firme: -2 },
    choque: 'Ele se levanta tão rápido que a cadeira cai. Fica parado em pé, respirando pelo nariz. E sai sem levantar a cadeira.', pos: 'Eu devia ter te dado um soco naquele dia. Vim sem raiva, por educação. Fala o que o senhor tem pra falar, olhando no meu olho.',
    vem: { semmedo: 'Heitor Camargo comentou no truco que "tem gente em Brasília latindo muito". Não citou nome. Agora ele muda de calçada quando te vê.', cede: 'Heitor te espera no estacionamento, de chapéu na mão. "O senhor ganhou. Só não deixa isso chegar na minha família."', denuncia: 'Heitor Camargo deu entrevista ao vivo, de bota, na porteira: "O presidente ameaçou o meu filho. Fala aqui na minha cara, se for homem."', contra: 'Heitor entra sem bater. "O senhor mexe com a minha terra, eu mexo com a sua. Meu sogro tem uns papéis da sua campanha."' }, familia: 'o filho, que mora em São Paulo' },

  ivone: { nome: 'Ivone Prates', nervo: 66, vitima: 'o filho dela, Rafael', idade: 57, cargo: 'Deputada', partido: 'Partido da União Sindical', votos: 48, rel: 32, grupo: 'trab', amigo: 'renata',
    cara: { pele: '#7a4b32', cabelo: 'curto', cor: '#3a2f2b', roupa: '#c33b2b', fem: 1, brinco: 1 },
    bio: 'Dirigiu ônibus em Porto Alegre por 22 anos e comandou a maior greve do transporte. Representa os sindicatos.',
    laco: 'Renata Vasques foi a defensora que tirou ela da cadeia numa greve. São como irmãs.',
    quer: 'Quer passe livre pra quem está desempregado procurar emprego. É por causa do filho.',
    segredo: ['O cunhado vende uniforme pro sindicato por três vezes o preço.', 'Furou uma greve em 1998 pra pagar o hospital do filho. Nunca contou pra ninguém.'],
    gosta: { justica: 2, bolso: 1.7, familia: 1, liberdade: .2, ordem: -.6, patria: 0 },
    acordo: { t: 'Criar o passe livre do desempregado', custo: 5, f: 22, g: { trab: 6, emp: -5 }, p: { renata: 5 }, r: 'Ela liga pro filho na sua frente e coloca no viva-voz. "Rafa, saiu." Do outro lado, ninguém fala por um tempo.' }, hon: ['grava'],
    abre: { contra: 'Presidente, vou falar do jeito que eu falo no terminal: esse seu "{p}" é ruim pro trabalhador. Os meus 48 são contra. Por que eu mudaria de ideia?', meio: 'Presidente, esse seu "{p}": metade do terminal gostou, metade xingou. Me explica com palavra simples, que é assim que eu vou ter que explicar pra eles.', favor: 'Presidente, esse seu "{p}" o pessoal do terminal gostou. Eu também. Agora eu quero saber onde está a pegadinha.' },
    cenas: [{ onde: 'Jantar no palácio. Ela veio de ônibus e fez questão de contar.', b: [
      [null, [['Explicar simples', 'Sem pegadinha: vou te dizer quem ganha e quem perde com isso.', '"Quem perde também? Ninguém nunca me fala quem perde." Ela puxa a cadeira pra perto.', 11, 0], ['Falar difícil', 'Trata-se de uma reestruturação do arcabouço nacional.', '"Traduz, que o meu ônibus passa às 22h."', -8, 0], ['Se fazer de igual', 'Eu também vim de baixo, Ivone.', '"De baixo de quê?"', -6, 0]]],
      ['Meu filho Rafael tem 26 anos. Mandou 200 currículos. No mês passado chamaram ele pra uma entrevista do outro lado da cidade. Sabe por que ele não foi?', [['Perguntar', 'Por quê?', '"R$ 11 de passagem. Ele teve vergonha de me pedir." Ela limpa os óculos sem precisar. "Eu dirigi ônibus 22 anos, presidente."', 13, 0], ['Julgar', 'Faltou vontade?', 'Ela coloca o talher na mesa. "Fala isso de novo."', -14, 0], ['Oferecer favor', 'Me manda o currículo dele, eu arrumo uma vaga.', '"E os outros 7 milhões, o senhor arruma também?"', -5, 1]]],
      ['Eu quero uma lei: quem está desempregado anda de ônibus de graça pra procurar trabalho. Só isso. Me chamaram de sonhadora.', [['Levar a sério', 'Quanto custa por ano? Vamos fazer a conta agora.', 'Vocês fazem a conta atrás do cardápio. Dá menos do que ela imaginava. Ela guarda o cardápio.', 13, 0], ['Adiar', 'Ótima ideia. Pro ano que vem.', '"O Rafael procura emprego este ano."', -6, 0], ['Barganhar', 'E os seus 48 votos vêm junto?', '"Se o ônibus sair, a gente entra. Nessa ordem."', 5, 0]]]] },
    { onde: 'O terminal de ônibus, às 5 da manhã. Ela te trouxe um café de R$ 2.', b: [
      ['Olha essa fila. Tem gente aqui desde as 3h. Eles não sabem que o senhor é o presidente, está escuro. Vai lá. Pergunta alguma coisa.', [['Ir', 'Você vai e pergunta pra uma senhora a que horas ela dorme.', '"Quando der, meu filho." Ivone ouviu. "Agora o senhor sabe mais que o seu ministro."', 14, 0], ['Recusar', 'Não é seguro, minha segurança não deixa.', '"Pra eles também não é seguro. Eles vêm igual."', -9, 0], ['Fazer foto', 'Chama o fotógrafo primeiro.', 'Ela joga o resto do café no chão.', -12, 0]]],
      ['Tem gente do sindicato dizendo que sentar com o senhor é traição. A Renata me falou pra te dar uma chance. Eu confio nela mais do que em mim. Ela está certa?', [['Ser humilde', 'Ainda não sei. Me cobra em um mês.', '"Resposta de motorista. A gente nunca promete a hora de chegar."', 13, 0], ['Garantir', 'Claro que está! Eu nunca vou te decepcionar.', '"Nunca é muito tempo, presidente."', -3, 0], ['Dividir', 'Cuidado com a Renata, ela pensa só nela.', 'O olhar dela muda. "Ela me tirou da cadeia. E o senhor, fez o quê?"', -15, 0]]]] }],
    perfil: 'Enfrentou polícia em greve e fala tudo na cara. A única coisa que derruba ela é vergonha do próprio passado.', labia: { desculpa: 2, negar: -2, agrado: -1, firme: -2 },
    choque: 'Ela fica de pé e fala alto, pro salão inteiro ouvir: "O QUÊ?" Os garçons param. Ela te encara, pega o casaco e sai.', pos: 'Eu contei pra Renata o que o senhor me falou. Ela disse pra eu não vir. Eu vim porque quero ouvir. Que palhaçada foi aquela?',
    vem: { cede: 'Ivone te procura no fim da sessão, com a voz fraca. "Se aquilo de 98 sair, eu não consigo mais entrar no terminal. O senhor tem os 48."', some: 'Ivone Prates entregou o crachá na portaria e sumiu. O sindicato diz que ela "está resolvendo um problema de família".', denuncia: 'Ivone subiu no teto de um ônibus com um megafone e contou tudo, palavra por palavra. O vídeo tem 30 milhões de views.' }, familia: 'o filho, Rafael' },

  augusto: { nome: 'Augusto Lacerda', nervo: 22, vitima: 'o pai dele, seu Antônio', idade: 49, cargo: 'Presidente da Câmara', partido: 'Aliança Liberal', votos: 40, rel: 28, grupo: 'emp', amigo: 'helena',
    cara: { pele: '#e9bd97', cabelo: 'penteado', cor: '#2a1f1a', roupa: '#1c1c22', gravata: '#3557d6' },
    bio: 'Decide o que entra em votação. Sem ele, o seu projeto nem é votado. É vaidoso, e tem um motivo que ninguém conhece.',
    laco: 'Sérgio Paiva quer o cargo dele. É ele quem segura a lei da Renata na gaveta.',
    quer: 'Quer ser reeleito presidente da Câmara e ter o retrato na parede onde o pai dele trabalhou de porteiro.',
    segredo: ['Usou avião da Força Aérea pra ir a um casamento na praia.', 'O livro que deixou ele famoso foi escrito por um estagiário.'],
    gosta: { liberdade: 1.5, patria: 1.2, bolso: .9, ordem: .9, familia: .6, justica: .1 },
    acordo: { t: 'Apoiar a reeleição dele em público', custo: 3, f: 24, p: { paiva: -12 }, r: 'Ele segura o seu ombro. "Meu pai abria aquela porta pra deputado que nem dava bom dia. O senhor não sabe o que fez hoje."' }, hon: ['guarda', 'aceita'],
    abre: { contra: 'Presidente, sou eu quem decide o que é votado naquela casa. E o seu "{p}", hoje, não entra na pauta. Seria ruim pra minha imagem. Me convença do contrário.', meio: 'Presidente, tenho 137 projetos na fila. O seu "{p}" é o 138º. Por que eu passaria ele na frente?', favor: 'Presidente, o seu "{p}" dá manchete, e eu gosto de manchete. Mas a pauta é minha. O que a Câmara ganha com isso?' },
    cenas: [{ onde: 'Jantar no palácio. Ele escolheu a cadeira com a melhor luz.', b: [
      [null, [['Dar palco', 'Quem anuncia a votação é o senhor, da tribuna, com o país assistindo.', 'Ele ajeita a gravata sem perceber. "Continue, estou ouvindo."', 11, 0], ['Mandar', 'Porque eu sou o presidente da República.', '"E eu sou o presidente da Câmara. Adivinha qual dos dois pauta."', -11, 0], ['Apelar', 'Pelo bem do Brasil, Augusto.', '"Os outros 137 também dizem isso."', -4, 0]]],
      ['Todo mundo acha que eu sou vaidoso. Eu sou. Mas o senhor sabe quem foi Antônio Lacerda?', [['Perguntar', 'Não sei. Quem foi?', '"Porteiro da Câmara por 31 anos. Meu pai. Abria a porta e ninguém dava bom dia pra ele." Ele baixa a voz. "Hoje eles dão bom dia pra mim."', 14, 0], ['Chutar', 'Claro, um grande político!', '"Era porteiro." Ele espera você se ajeitar na cadeira. "O senhor podia só ter perguntado."', -8, 0], ['Cortar', 'O que isso tem a ver com o meu projeto?', '"Tudo. Mas deixa pra lá."', -9, 0]]],
      ['Na parede do salão tem o retrato de todos que presidiram aquela casa duas vezes. Fica bem em frente à porta dele. A eleição é logo, e o Paiva quer a minha cadeira.', [['Oferecer apoio', 'E se eu dissesse em público que quero o senhor ali?', 'Ele fica sem palavras, o que nunca acontece. "Aí o seu projeto entrava na pauta na mesma semana."', 13, 0], ['Ficar em cima do muro', 'Não me meto em briga da Câmara.', '"Quem não se mete também escolhe."', -5, 0], ['Zombar', 'Tudo isso por um retrato?', 'Ele olha pra porta. "É. Tudo isso por um retrato."', -13, 0]]]] },
    { onde: 'O salão da Câmara, vazio, às 11 da noite. Ele te levou pra ver a porta.', b: [
      ['Era aqui que ele ficava. Oito horas em pé. Eu fazia lição de casa ali, naquele canto. O senhor é a primeira pessoa que eu trago.', [['Ficar em silêncio', 'Você não fala nada. Só cumprimenta a porta com a cabeça: "Bom dia, seu Antônio."', 'Augusto vira o rosto rápido. Demora pra voltar.', 15, 0], ['Aproveitar', 'Isso daria uma bela reportagem.', '"Não. Isso não." É a primeira vez que ele recusa uma câmera.', -8, 0], ['Apressar', 'Bonito. E a pauta?', '"Tá tarde, presidente."', -10, 0]]],
      ['Se eu pautar a lei da Renata, meu partido me engole. Se eu não pautar, ela me chama de covarde. O que o senhor faria no meu lugar?', [['Aconselhar', 'Pautava e deixava o plenário decidir. Covarde é quem tranca a porta.', '"Trancar a porta..." Ele olha pra trás. "Meu pai ia gostar dessa."', 12, 0], ['Fugir', 'Ainda bem que não estou no seu lugar.', '"Pois é. Ninguém nunca está."', -4, 0], ['Barganhar', 'Pauta a minha e esquece a dela.', '"Ela vai saber que foi o senhor que disse isso."', -6, 0]]]] }],
    perfil: 'Morre de medo de escândalo. Se a ameaça for contra a imagem dele, dobra.', labia: { desculpa: 1, negar: 1, agrado: 2, firme: -1 },
    choque: 'Ele ri, esperando você rir também. Você não ri. A mão dele derruba a taça, e ele fica olhando o vinho escorrer.', pos: 'Eu fiquei repassando aquela conversa na cabeça. Devo ter ouvido errado. Diga que eu ouvi errado, presidente.',
    vem: { cede: 'Augusto Lacerda colocou o seu projeto na pauta e mandou um recado por escrito, sem assinatura: "Feito. Não me procure mais por esse assunto."', some: 'Augusto Lacerda pediu licença médica e embarcou de madrugada. O vice assumiu a Câmara, e ele pauta qualquer coisa.', denuncia: 'Augusto Lacerda convocou a imprensa, chorou diante das câmeras e contou da ameaça. Foi o melhor discurso da vida dele.' }, familia: 'o pai, seu Antônio, de 84 anos' },

  helena: { nome: 'Helena Furtado', nervo: 82, vitima: 'o irmão dela', idade: 66, cargo: 'Ministra do STF', partido: 'Supremo Tribunal Federal', votos: 0, rel: 22, amigo: 'aurelio',
    cara: { pele: '#e8c3a0', cabelo: 'chanel', cor: '#c9c5bf', roupa: '#15151a', fem: 1, oculos: 1, renda: 1 },
    bio: 'É quem pode derrubar a sua lei mesmo depois de aprovada. Já derrubou medidas de cinco presidentes. Se aposenta em dois anos.',
    laco: 'Deu aula pra Augusto Lacerda na faculdade. Confia no delegado Aurélio Dantas.',
    quer: 'Quer que nenhum governo possa cortar dinheiro da Justiça. Já viu um inocente pagar por isso.',
    segredo: ['O genro dela é advogado de uma empresa que ela julgou.', 'Em 2009, mudou um voto depois de um telefonema do palácio.'],
    gosta: { liberdade: 1.6, justica: 1.5, ordem: .9, patria: .2, familia: .3, bolso: -.6 },
    acordo: { t: 'Garantir por lei o orçamento da Justiça', custo: 5, f: 0, rel: 26, aprov: -3, r: '"Isso não compra voto meu nenhum", ela avisa. E depois, mais baixo: "Mas eu vou dormir melhor. Obrigada."' }, hon: ['grava'],
    abre: { contra: 'O senhor sabe que o seu "{p}" vai cair na minha mesa. Pelo que li, ele bate de frente com a Constituição. Aceitei jantar por educação. Não me peça voto.', meio: 'O senhor sabe que o seu "{p}" pode cair na minha mesa. Tem pontos frágeis. Aceitei jantar por educação. Não me peça voto.', favor: 'O seu "{p}" não me parece ilegal, à primeira vista. Digo isso como cidadã, não como juíza. E não me peça voto.' },
    cenas: [{ onde: 'Jantar no palácio. Ela sentou na ponta da cadeira, com o casaco no colo.', b: [
      [null, [['Respeitar o limite', 'Não vou pedir. Quero só entender como a senhora pensa.', 'Ela pendura o casaco. "Então podemos jantar."', 12, 0], ['Testar', 'Mas se eu mudasse uma coisinha no texto, a senhora aceitaria?', 'Ela já está de pé. "O senhor acabou de pedir."', -14, 7], ['Elogiar', 'A senhora parece bem mais jovem que na TV.', '"E o senhor parece igual."', -6, 0]]],
      ['Vou te contar um processo. Um pedreiro, Jorge, preso no lugar de outro. O caso ficou três anos parado. Sabe por quê? Um governo cortou a verba, e aquela cidade ficou sem juiz.', [['Perguntar mais', 'E o que aconteceu com o Jorge?', '"Saiu com a filha já falando. Quando entrou, ela ainda mamava." Ela tira os óculos. "Eu assinei a soltura. Três anos atrasada."', 13, 0], ['Se defender', 'Não foi no meu governo.', '"Eu não disse que foi. Mas o senhor cortou 8% este ano."', -8, 0], ['Generalizar', 'A Justiça é lenta mesmo.', '"A Justiça é gente, presidente. Quando falta gente, ela para."', -5, 0]]],
      ['Cinco presidentes sentaram comigo. Todos me perguntaram quanto custava um voto. Nenhum perguntou quanto custava um juiz.', [['Perguntar', 'E quanto custa um juiz, ministra?', 'Ela ri baixinho, surpresa. E responde, com números, por meia hora. Você toma nota.', 14, 0], ['Ofertar', 'E quanto custa um voto?', '"O jantar acabou."', -16, 14], ['Desviar', 'O orçamento está apertado pra todo mundo.', '"Está. Pro Jorge também estava."', -5, 0]]]] },
    { onde: 'A biblioteca da casa dela. Tem um gato dormindo em cima da Constituição.', b: [
      ['Me aposento em dois anos. Fico pensando em qual decisão minha vão lembrar. O senhor pensa nisso?', [['Refletir', 'Penso. E tenho medo de ser lembrado pela errada.', '"Então o senhor ainda tem salvação." Ela serve mais chá.', 13, 0], ['Se gabar', 'Vão lembrar de mim como o maior de todos.', '"Cinco me disseram isso. Preciso olhar no Google o nome de dois."', -8, 0], ['Aproveitar', 'Pode ser a decisão que salva o meu projeto.', 'O gato abre um olho. Ela fecha os dois. "Quase, presidente. Quase."', -10, 3]]],
      ['Se um dia eu decidir contra o senhor, e é bem possível, o que o senhor vai fazer?', [['Aceitar', 'Cumprir. E reclamar no chuveiro.', 'Ela ri de verdade. "É só isso que eu peço. Que cumpra."', 14, 0], ['Ameaçar de leve', 'Espero que a senhora pense bem antes.', '"Isso foi um conselho ou um aviso?"', -12, 5], ['Fugir', 'Não vamos pensar no pior.', '"Eu sou paga pra pensar no pior."', -3, 0]]]] }],
    perfil: 'Não se assusta e conhece a lei melhor que você. Ameaçar um juiz é o pior crime que você pode cometer aqui.', labia: { desculpa: 1, negar: -2, agrado: -2, firme: -1 },
    choque: 'Ela tira os óculos, limpa e coloca de novo. "Vou fingir que o senhor teve um mal súbito." E apaga a luz do escritório com você dentro.', pos: 'Em 40 anos de profissão, julguei muita gente que fez o que o senhor fez. Vários sentaram no meu gabinete e se explicaram. Pode começar.',
    vem: { semmedo: 'Helena Furtado pediu pra acelerar todos os processos contra o governo. Não deu explicação. Não precisava.', cede: 'Helena Furtado mandou entregar um envelope. Dentro, uma folha em branco. O recado é claro: ela não vai se meter na sua lei.', finge: 'Helena Furtado te mandou um cartão educado: "Refleti sobre a nossa conversa." Ela nunca manda cartão.', denuncia: 'O Supremo inteiro apareceu junto diante das câmeras. Helena Furtado leu a ameaça em voz alta.', contra: 'Helena te recebe em pé. "O senhor desenterrou 2009. Então vai lembrar de quem deu aquele telefonema. O homem trabalha hoje no seu gabinete."' }, familia: 'a filha e o neto' },

  aurelio: { nome: 'Aurélio Dantas', nervo: 97, vitima: 'o irmão dele', idade: 54, cargo: 'Diretor da Polícia Federal', partido: 'Polícia Federal', votos: 0, rel: 24, amigo: 'otavio',
    cara: { pele: '#8f5f42', cabelo: 'raspado', cor: '#3b322d', roupa: '#2c3440', gravata: '#15181d', barba: 1 },
    bio: 'É quem investiga você. Vinte anos de polícia e nenhum escândalo. Já prendeu o próprio padrinho de casamento.',
    laco: 'Caça na fronteira a mesma facção que matou a testemunha de Otávio Brandt.',
    quer: 'Quer de volta a verba da operação na fronteira. Um agente dele morreu sem colete.',
    segredo: ['Escondeu o erro de um agente novo pra salvar a carreira do rapaz.', 'A filha foi pega dirigindo bêbada, e ele ligou pro delegado.'],
    gosta: { ordem: 2, justica: 1.4, patria: 1.1, familia: 1, liberdade: .2, bolso: -.8 },
    acordo: { t: 'Devolver a verba da operação na fronteira', custo: 5, f: 0, rel: 26, p: { otavio: 6 }, r: '"Não fico devendo nada ao senhor", ele avisa. Na saída, para na porta. "Mas são 140 coletes. Eu contei."' }, hon: ['prende'],
    abre: { contra: 'Presidente, eu não voto, então o seu "{p}" não é problema meu. O meu problema é outro: em 20 anos, ninguém me chamou pra jantar de graça. O que o senhor quer?', meio: 'Presidente, eu não voto, então o seu "{p}" não é problema meu. O meu problema é outro: em 20 anos, ninguém me chamou pra jantar de graça. O que o senhor quer?', favor: 'Presidente, eu não voto, então o seu "{p}" não é problema meu. O meu problema é outro: em 20 anos, ninguém me chamou pra jantar de graça. O que o senhor quer?' },
    cenas: [{ onde: 'Jantar no palácio. Ele sentou de frente pra porta e não tocou na comida.', b: [
      [null, [['Ser direto', 'Saber o que falta pra sua equipe trabalhar.', 'Ele pega o garfo pela primeira vez. "Isso é uma pergunta de verdade ou é discurso?"', 10, 0], ['Sondar', 'Saber se tem alguma investigação contra mim.', '"Agora tem um motivo pra ter."', -12, 9], ['Disfarçar', 'Nada demais, só conhecer o senhor.', '"É o que todos dizem antes de pedir."', -4, 2]]],
      ['Perdi um agente mês passado. Tiago, 29 anos. Levou um tiro na fronteira. O colete dele estava vencido, porque a verba do novo foi cortada. O senhor mandou uma nota de duas linhas.', [['Assumir', 'O corte foi assinado por mim. Eu não sabia do colete, mas devia saber.', 'Ele fica um tempo te olhando. "O senhor é o primeiro que não culpou a planilha."', 14, 0], ['Culpar outro', 'Quem cortou foi a Fazenda.', '"A assinatura era a sua. Eu li."', -11, 0], ['Prometer homenagem', 'Vamos dar o nome dele a uma rua.', '"A mãe dele não quer rua. Quer que não aconteça com o próximo."', -5, 0]]],
      ['Ele tinha uma filha de 4 meses. O nome dela é Alice. Eu fui dar a notícia. O senhor já teve que fazer isso?', [['Escutar', 'Não. Como foi?', 'Ele conta. Demora. No fim, os dois pratos esfriaram e ninguém reparou.', 13, 0], ['Oferecer dinheiro', 'Posso mandar uma ajuda, sem ninguém saber.', '"Sem ninguém saber." Ele repete devagar, como quem anota.', -8, 8], ['Fugir', 'Não consigo nem imaginar. Vamos pedir a sobremesa?', 'Ele olha pra você como se olha um suspeito.', -10, 2]]]] },
    { onde: 'Um campo de tiro da Polícia Federal. Ele treina sozinho às 6 da manhã.', b: [
      ['Já prendi o meu padrinho de casamento. A minha mulher ficou um ano sem falar comigo. Me pergunte se eu me arrependo.', [['Perguntar', 'O senhor se arrepende?', '"De ter prendido, não. De não ter percebido antes, todo dia."', 12, 0], ['Se preocupar', 'E se fosse eu, o senhor me prendia?', '"O senhor sabe a resposta. Por que perguntou?"', -9, 7], ['Elogiar', 'O Brasil precisa de mais homens assim.', '"O Brasil precisa de menos padrinhos assim."', 3, 0]]],
      ['Vou perguntar uma vez só. Se eu abrir uma investigação e o seu nome aparecer no meio, o que acontece comigo?', [['Dar garantia', 'Nada. O senhor continua no cargo e faz o seu trabalho.', 'Ele concorda com a cabeça, uma vez. Pra ele, isso é um abraço.', 14, 0], ['Pedir aviso', 'Só me avisa antes, por consideração.', '"Avisar antes tem nome, presidente. É crime."', -13, 11], ['Garantir inocência', 'Meu nome não vai aparecer.', '"Todos dizem isso."', -3, 2]]]] }],
    perfil: 'Ameaçar o chefe da polícia é pedir pra ser preso.', labia: { desculpa: 1, negar: -2, agrado: -2, firme: -2 },
    choque: 'Ele não muda a expressão. Olha o relógio e anota a hora num caderninho. "Vinte e uma e quarenta e sete."', pos: 'O senhor tem ideia do que fez? Eu estou aqui sem gravador. É a única chance que eu dou pra alguém. Fala.',
    vem: { denuncia: 'A Polícia Federal abriu um inquérito com o seu nome na capa. A primeira testemunha é o próprio diretor.', contra: 'Aurélio aparece no palácio sem farda. "O senhor descobriu uma coisa errada que eu fiz. Eu vou contar pro meu superior amanhã. Antes, o senhor vai devolver a verba da fronteira."' }, familia: 'a filha, de 20 anos' }
};
const BAIXO = 80; // deputados sem líder: vão para onde o povo for

const HONTXT = {
  aceita: 'Dinheiro abre essa porta.', guarda: 'Se receber proposta de suborno, recusa e guarda pra usar depois.',
  grava: 'Se receber proposta de suborno, grava tudo e entrega.', prende: 'Oferecer dinheiro pra ele é pedir pra ser preso.'
};

const EVENTOS = [
  { id: 'padaria', t: 'Você foi vaiado numa padaria', x: 'O vídeo tem 14 milhões de views. No fundo, dá pra ouvir alguém pedindo dois pães.', o: [
    ['Voltar lá e pagar o café de todo mundo', { limpo: -1, aprov: 5, g: { trab: 3 } }, 'O segundo vídeo teve 9 milhões. Já é alguma coisa.'],
    ['Dizer que eram atores', { aprov: -4, g: { jov: -4 } }, 'O padeiro postou o RG.']] },
  { id: 'audio', t: 'Vazou um áudio seu', x: 'Quinze segundos. Você chama a própria base de "cambada".', cond: E => E.susp > 15, o: [
    ['Admitir e pedir desculpa', { aprov: -3, susp: -4, p: { paiva: 2 } }, 'Durou dois dias no noticiário. Podia ser pior.'],
    ['Falar que é inteligência artificial', { aprov: 2, susp: 9 }, 'Um perito de 19 anos provou que era você. Ao vivo.']] },
  { id: 'caio', t: 'Caio foi visto com um jornalista', x: 'O seu chefe de gabinete jurou que era aniversário do primo. O primo dele faz aniversário em março.', cond: E => E.sem >= 4, o: [
    ['Confiar nele', { caio: 'confia' }, ''], ['Demitir', { caio: 'demite' }, ''], ['Contar pra ele uma mentira e ver se vaza', { caio: 'isca' }, '']] },
  { id: 'greve', t: 'Caminhoneiros ameaçam parar', x: 'Eles querem uma reunião até meia-noite. Não disseram qual meia-noite.', o: [
    ['Receber todo mundo no palácio', { limpo: -2, aprov: 3, g: { trab: 4, cam: 2 } }, 'Levaram churrasco. A reunião virou outra coisa.'],
    ['Chamar a polícia', { aprov: -5, g: { trab: -6, emp: 4 }, p: { ivone: -9 } }, 'A foto do dia não te favoreceu.']] },
  { id: 'pesquisa', t: 'Um instituto oferece pesquisa "ajustada"', x: '"Todo governo faz, presidente. É só um arredondamento." O arredondamento é de 22 pontos.', o: [
    ['Aceitar', { sujo: -2, aprov: 8, susp: 8 }, 'Você amanheceu amado. No papel.'],
    ['Recusar e divulgar a oferta', { aprov: 3, susp: -6, p: { aurelio: 7 } }, 'O delegado Aurélio mandou um "ok" no WhatsApp. É muito, vindo dele.']] },
  { id: 'enchente', t: 'Enchente em três estados', x: 'O país parou pra acompanhar. Ninguém quer saber de projeto esta semana.', o: [
    ['Ir pra lá de bota e sem discurso', { limpo: -3, aprov: 9 }, 'Ninguém filmou direito. Mesmo assim, contaram.'],
    ['Aproveitar que ninguém olha pra Brasília', { susp: -9, aprov: -7 }, 'Funcionou. Você preferia não ter pensado nisso.']] },
  { id: 'influ', t: 'Uma influenciadora fez dança com o seu projeto', x: 'Vinte e dois milhões de seguidores. A letra está errada, mas é a favor.', o: [
    ['Dançar junto', { g: { jov: 8, apo: -4 }, aprov: 1 }, 'Você errou o passo. Virou figurinha.'],
    ['Mandar corrigir a letra', { g: { jov: -5, ser: 3 } }, 'Ela apagou o vídeo e postou outro, sobre censura.']] },
  { id: 'cpi', t: 'Estão recolhendo assinatura pra uma CPI', x: 'Faltam 12 nomes. O assunto é "tudo".', cond: E => E.susp > 35, o: [
    ['Gastar com emendas pra esvaziar', { limpo: -5, susp: -8 }, 'Doze deputados descobriram outros compromissos.'],
    ['Deixar rolar', { susp: 8, p: { otavio: 4 } }, 'A CPI foi criada. O lanche do primeiro dia custou R$ 40 mil.']] },
  { id: 'mae', t: 'Sua mãe deu entrevista', x: '"Ele sempre foi teimoso, mas não é má pessoa." Foi a melhor coisa que falaram de você no mês.', o: [
    ['Levar ela pra morar no palácio', { aprov: 4, g: { apo: 5, rel: 4 } }, 'Ela trocou as cortinas e demitiu um assessor.'],
    ['Pedir pra ela não falar mais', { aprov: -5, g: { apo: -6 } }, 'Ela contou isso na entrevista seguinte.']] },
  { id: 'dossie', t: 'Um envelope debaixo da porta', x: 'Tem um dossiê sobre um político da Câmara. Não tem remetente.', o: [
    ['Ler', { dossie: 1, susp: 5 }, ''], ['Entregar pra Polícia Federal', { susp: -7, p: { aurelio: 9 } }, 'Aurélio abriu na sua frente e fechou. "Fez certo."']] },
  { id: 'apagao', t: 'Apagão de 40 minutos no Nordeste', x: 'A companhia culpou um urubu. O urubu não comentou.', o: [
    ['Assumir e explicar em rede nacional', { aprov: 3, g: { ser: 3 } }, 'Metade do país não viu porque ainda estava sem luz.'],
    ['Culpar o urubu', { aprov: -2, g: { jov: 6 } }, 'O urubu ganhou 3 milhões de seguidores.']] },
  { id: 'empresario', t: 'Um empresário quer "ajudar"', x: 'Ele trouxe uma mala. Disse que é só o presente. A mala é o presente do presente.', o: [
    ['Aceitar a mala', { sujo: 9, susp: 11 }, 'Era couro legítimo.'],
    ['Mandar ele embora com a mala', { susp: -3, aprov: 1 }, 'O segurança ajudou a carregar. Pesava bastante.']] },
  { id: 'debate', t: 'Um professor te desafiou pra um debate', x: 'Ele dá aula no ensino médio e tem 200 vídeos desmontando o seu projeto.', o: [
    ['Aceitar', { sorte: 1 }, ''], ['Fingir que não viu', { g: { jov: -4, ser: -4 } }, 'Ele debateu com uma cadeira vazia. A cadeira foi bem.']] }
];

const FUMACA = ['Governo estuda trocar a cor da faixa presidencial', 'Presidente diz que coxinha se come pela ponta e divide o país', 'Palácio anuncia concurso pra escolher o cachorro oficial', 'Presidente aparece de crocs em cerimônia militar', 'Governo quer saber: é biscoito ou bolacha? Consulta pública abre hoje', 'Presidente afirma ter visto um disco voador em Varginha'];

// Resposta que combina com o argumento usado: [quando funciona, quando não cola]
const RESP_POL = {
  bolso: ['Se dá pra provar que o dinheiro volta, eu consigo defender isso lá dentro.', 'O senhor está falando de dinheiro. O meu problema com o projeto não é dinheiro.'],
  ordem: ['Segurança e regra clara. Com isso a minha bancada concorda.', 'Mais controle? Foi por ter controle demais que eu entrei na política.'],
  familia: ['Falou de família, falou com o meu eleitor. Isso eu levo pra casa.', 'Usar a família dos outros pra vender projeto não me convence.'],
  liberdade: ['Deixar a pessoa decidir a própria vida. Nisso eu acredito.', 'Bonita palavra, liberdade. Só não vi ela escrita no projeto.'],
  justica: ['Se é pra diminuir a diferença entre quem tem e quem não tem, estou ouvindo.', 'Lá vem o discurso de rico contra pobre. Comigo não funciona.'],
  patria: ['O Brasil fazendo antes dos outros. Eu gosto de estar nessa foto.', 'Bandeira não responde a minha pergunta, presidente.']
};
const RESP_POVO = {
  bolso: ['Se sobrar mais no fim do mês, eu apoio.', 'Todo político promete dinheiro. Eu nunca vi chegar.'],
  ordem: ['É disso que a gente precisa: alguém que ponha ordem.', 'Isso aí é pra me proteger ou pra mandar em mim?'],
  familia: ['Se é bom pra dentro de casa, é bom pra mim.', 'Da minha família cuido eu, presidente.'],
  liberdade: ['Isso! Menos gente mandando na minha vida.', 'Liberdade pra fazer o quê? Não entendi.'],
  justica: ['Já era hora de pensar em quem está embaixo.', 'E quem trabalhou pra ter o que tem, como fica?'],
  patria: ['Dá orgulho ouvir isso.', 'Orgulho não paga boleto.']
};

// Pistas sobre o que a ameaça causa em cada tipo de pessoa (o jogador só descobre jogando)
const AMEACAS = {
  carreira: { t: 'Ameaçar a carreira', x: 'Mais leve. Pouca gente se assusta com isso.', medo: 55, susp: 5, f: n => `"${n}, ou você vota comigo, ou eu acabo com a sua carreira. Não sobra nem pra vereador."` },
  familia: { t: 'Ameaçar a família', x: 'Pesado e sem volta. A pessoa fica sem saída, e pode fazer qualquer coisa.', medo: 90, susp: 11, f: (n, fam) => `"${n}, presta atenção. Ou você faz isso, ou ${fam} vai pagar com a vida. Eu sei onde encontrar."` },
  segredo: { t: 'Usar o segredo', x: 'Funciona melhor com quem tem muito a perder.', medo: 72, susp: 4, f: n => `Você coloca um envelope na mesa. "${n}, eu sei disso aqui. Ou vota comigo, ou amanhã o país inteiro vai saber."` }
};

// Jantar depois da ameaça: três rodadas para levar na lábia. [fala, resposta se cola, resposta se não cola]
const LABIA = [
  { desculpa: ['Eu passei do limite. Não tem desculpa. Eu estava desesperado e descontei em você.', 'O ombro da pessoa abaixa um pouco. "Pelo menos o senhor não está fingindo que não aconteceu."', '"Desculpa não apaga o que eu ouvi."'], negar: ['Ameaça? Você entendeu tudo errado. Eu estava falando dos perigos da cidade.', 'Silêncio. "Será? Eu estava nervoso mesmo naquele dia..."', '"Não faz isso. Não me chama de louco."'], agrado: ['Esquece aquilo. Me fala o que você precisa, qualquer coisa, e eu resolvo hoje.', '"Qualquer coisa?" O tom muda na hora.', '"Primeiro me ameaça, depois quer me comprar?"'], firme: ['Eu falei sério. E continuo falando.', 'A pessoa engole seco e não responde. Ficou com medo de novo.', '"Então a gente não tem mais nada pra conversar."'] },
  { desculpa: ['Eu coloquei segurança na sua casa hoje. Não é pra te vigiar, é pra você dormir.', '"Eu vi o carro." Uma pausa longa. "Obrigado, eu acho."', '"Tira esse carro da minha porta."'], negar: ['Pensa comigo: por que eu ameaçaria justo quem eu mais preciso?', '"É... não faz sentido mesmo."', '"É isso que eu venho me perguntando há dias."'], agrado: ['Aquele pedido que você me fez no começo. Ainda está de pé, e eu não esqueci.', '"O senhor lembra disso?" Pela primeira vez na noite, um quase sorriso.', '"Não coloca isso no meio. Não hoje."'], firme: ['Você já contou pra alguém? Porque isso seria um erro.', '"Não contei. Juro que não contei."', '"Contei. E deixei tudo escrito num lugar seguro."'] },
  { desculpa: ['Me dá uma chance de consertar. Se eu errar de novo, pode falar tudo pra imprensa.', '"Uma chance. Uma." E estende a mão, meio de lado.', '"Eu vou pensar. Mas não conta comigo."'], negar: ['Vamos fazer assim: aquela conversa nunca existiu.', '"Que conversa?" E pega o cardápio.', '"Pra mim ela existiu. E vai existir pra sempre."'], agrado: ['Fica do meu lado e ninguém nunca mais vai encostar em você.', '"Do seu lado, então." Um brinde curto, sem barulho.', '"Quem encostou em mim foi o senhor."'], firme: ['Então estamos entendidos. Você sabe o que tem que fazer.', '"Sei." Os olhos não saem do prato.', 'A pessoa se levanta no meio da sua frase.'] }
];
const LABIA2 = [
  { desculpa: ['Eu queria voltar atrás. De verdade. Hoje eu vim ouvir, não falar.', '"Então ouve: eu tive medo de abrir a minha própria porta." Mas a voz já não treme.', '"O senhor já disse isso no outro jantar."'], negar: ['Você anda dormindo mal. Está vendo coisa onde não tem.', '"Pode ser... Faz dias que a minha cabeça não para."', '"Eu sei muito bem o que eu ouvi."'], agrado: ['Trouxe isso assinado. É o que você pediu lá atrás, sem pegadinha.', 'Lê a folha duas vezes. "Se eu aceitar, isso acaba?"', 'Empurra a folha de volta. "Eu não estou à venda."'], firme: ['Olha pra mim. O que eu falei é sério. Se você não fizer, o negócio vai ficar feio pro seu lado.', 'O copo bate na mesa. "Eu entendi. Não precisa repetir. Eu entendi."', '"Pode falar mais alto? O pessoal da outra mesa não ouviu."'] },
  { desculpa: ['Se você quiser levantar e ir embora, eu não vou atrás.', 'Olha pra porta. E continua na cadeira.', 'Levanta e vai embora.'], negar: ['Ninguém nunca vai acreditar numa história dessas.', '"Eu sei. Já pensei nisso todas as noites."', '"Quer apostar?"'], agrado: ['Você do meu lado vai muito longe. Pensa no que dá pra fazer com isso.', '"Eu penso." Demora. "E isso me assusta mais ainda."', '"Do seu lado é o último lugar onde eu quero estar."'], firme: ['Eu sei a hora que a sua família sai de casa. Todo dia. Quer que eu diga?', '"Não." Sai quase sem voz. "Por favor, não."', '"Sabe a hora? Que bom. Vou avisar isso pro delegado também."'] }
];
const LABIA3 = [
  { desculpa: ['Isso termina hoje. Do jeito que você quiser que termine.', '"Eu quero minha vida de volta. Me dá isso e eu nunca falei com o senhor."', '"Terminou no dia em que o senhor abriu a boca."'], negar: ['A gente nunca se encontrou aqui. Nem das outras vezes.', '"Que outras vezes?" Um riso nervoso, curto.', '"Eu guardei a nota dos três jantares."'], agrado: ['Última oferta: você me ajuda nessa, e eu te ajudo pelo resto da vida.', 'Fecha os olhos. "Tá. Tá bom."', '"O resto da vida do senhor vai ser atrás das grades."'], firme: ['Eu não vou convidar pra um quarto jantar. Você entende o que isso quer dizer?', 'Só balança a cabeça, sem conseguir responder.', '"Entendo. Quer dizer que o senhor está com medo."'] },
  { desculpa: ['Vai pra casa. Abraça quem você ama. Eu não vou mais te procurar.', 'Fica um tempo em pé do lado da mesa. Vai embora devagar, sem olhar pra trás.', '"Eu ia fazer isso de qualquer jeito."'], negar: ['Se alguém perguntar, a gente falou de futebol.', '"Que time eu disse que torcia?"', '"Vou dizer exatamente do que a gente falou."'], agrado: ['Amanhã sai no Diário Oficial tudo o que você sempre pediu.', '"Amanhã." Guarda o guardanapo no bolso, de lembrança.', '"Guarda pra alguém que o senhor não ameaçou."'], firme: ['Então fala em voz alta. O que você vai fazer na votação?', '"Votar a favor." Fala olhando pro chão. "Vou votar a favor."', '"Vou subir na tribuna. É isso que eu vou fazer."'] }
];
// O que a pessoa diz no começo de cada rodada: [quem tem medo, quem não tem]
const LABIA_ABRE = [null, [['Eu não contei pra ninguém. Nem em casa. O que mais o senhor quer de mim?', 'Voltei porque não gosto de deixar conversa pela metade. Fala.'], ['Eu tenho pesadelo com o senhor. Sabia? Todo dia o mesmo.', 'Eu contei pro meu advogado que vinha. Só pra o senhor saber.']], [['Eu não aguento um quarto jantar. Me fala exatamente o que eu tenho que fazer.', 'É a última vez que eu sento com o senhor. Aproveita.'], ['E se eu fizer tudo, o senhor promete que acabou?', 'Acabou o tempo. Mais alguma coisa?']]];
const LABIAS = [LABIA, LABIA2, LABIA3];
const LABIA_NOME = { desculpa: 'Pedir desculpa', negar: 'Fingir que não ameaçou', agrado: 'Agradar', firme: 'Mostrar que é sério' };
