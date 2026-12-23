# papodemundo_ - fábrica de vídeos (Instagram Reels, 9:16)

Branch só de mídia e código dos vídeos da página @papodemundo_. Não faz parte do app deste repositório.

- videos/: vídeos finais (mp4). O link bruto (raw.githubusercontent.com/<dono>/<repo>/papodemundo-media/videos/<arquivo>) é o que o Metricool/Picsart puxa.
- code/video1_mosca, code/video2_cerebro, code/video3_celular, code/video4_cachorro, code/video6_mae, code/video7_geladeira, code/video8_despertador: geradores completos (desenho com PIL, voz via Speko, SFX/música em numpy, mux com ffmpeg). Cada pasta: gen.py (personagens + cenas + render), audio.py (mix), timeline.py (cenas e legendas), tr.py (tempo das palavras com faster-whisper).
- Para um vídeo novo: copie a pasta mais recente de code/ (video4_cachorro tem wsqueeze.py, que corta pausas/risadas pelos tempos do whisper, e verify.py que confere a legenda também pelo início real da voz), troque as falas (timeline.py), reescreva as cenas em gen.py, gere as vozes, rode tr.py, gen.py video, audio.py e junte com ffmpeg.

## Voz por vídeo
Regra do dono: vozes brasileiras (A: Caio/Luana) por padrão. Sotaque de Portugal (B: Cartesia) só em 1 a cada 4 vídeos — só use B se os 3 vídeos anteriores desta lista foram A.

- 2026-12-07 | mosca | B
- 2026-12-07 | cerebro_3am | B
- 2026-12-08 | celular (E se você fosse o seu celular?) | A (narração Luana, celular Caio)
- 2026-12-09 | cachorro (E se o seu cachorro pudesse falar?) | A (narração Luana, cachorro = Caio com tom +3 semitons)
- 2026-12-10 | mae_acha (Mãe brasileira acha tudo em 3 segundos) | A (narração Luana, mãe = Luana com tom -2 semitons, filho = Caio com tom +2 semitons)
- 2026-12-11 | geladeira (Você é a geladeira às 3 da manhã) | A (narração Caio, geladeira = Luana com tom -3 semitons, pessoa = Caio com tom +3 semitons)
- 2026-12-12 | despertador (Você é o despertador às seis da manhã) | A (narração Caio, alarme = Caio com tom +4 semitons, dona = Luana com tom -3 semitons)

## Cidades (página do Facebook "Raio X das Cidades")
A página @papodemundo_ está pausada desde 13/12/2026. Os vídeos de cidades ficam em cidades/videos e o código em cidades/code (gen.py desenha com PIL na identidade da página, audio.py mistura voz + música + efeitos, tl.py monta o tempo a partir de words.json, gap.py corta pausas pela transcrição).
Dados: IBGE. Para baixar a tabela inteira use apify web-fetch com Accept: application/json e /f/c/h/n, por região (n6/in n2 1..5), e confira que a soma dá 203.080.756 e 5.570 municípios. Nomes: servicodados.ibge.gov.br/api/v1/localidades/municipios/ID1|ID2?view=nivelado.

### Vídeos
| data | tema | gancho | views | coment. | compart. |
|---|---|---|---|---|---|
| 2026-12-14 21:00 | 5 menores cidades do Brasil (Censo 2022, tabela 4709) | "A menor cidade do Brasil tem só 833 moradores" + contagem 5→1 | | | |
| 2026-12-15 19:00 (refeito: revelação com suspense, "é..." alongado + pausa com rufar, tela sincronizada) | 5 maiores cidades que não são capitais (Censo 2022, tabela 4709) | "Você sabia qual é a maior cidade do Brasil que não é capital?" + contagem 5→1, voz Talis | | | |
| 2026-12-16 18:00 | [formato b: curiosidade] Cândido Godói (RS), a Terra dos Gêmeos (1 em cada 10 nascimentos na Linha São Pedro) | "Você sabia que existe uma cidade no Brasil onde nascem gêmeos o tempo todo?" + revelação do nome com "é...", voz Talis | | | |
| 2026-12-17 18:00 | [formato a: ranking] Estados com mais municípios: MG 853, SP 645, RS 497, BA 417, PR 399 (Norte inteiro: 450; RR 15, DF 1) | "Você sabia qual é o estado com mais cidades do Brasil?" + contagem 5→1, mapa do Brasil por UF, revelação com "é...", voz Talis | | | |
| 2026-12-18 18:00 | [formato b: curiosidade] São Félix do Xingu (PA), a cidade com o maior rebanho bovino do Brasil (2.730.818 bois em 2025, 65.418 moradores: mais de 40 bois por pessoa) | "Você sabe qual cidade do Brasil tem mais boi do que qualquer outra?" + revelação com "é...", voz Talis | | | |
| 2026-12-19 18:00 | [formato a: ranking] Cidades mais apertadas (hab/km²): 1º Taboão da Serra 13.417, 2º Diadema 12.796, 3º São João de Meriti 12.522, 4º Osasco 11.217, 5º Carapicuíba 11.202; SP capital 10º (7.528); Taboão = 562x a média do Brasil | "Você sabe qual é a cidade mais apertada do Brasil?" + quadrado de 1 km² enchendo de gente, revelação com "é...", voz Talis | | | |
| 2026-12-20 18:00 | [formato b: curiosidade] Vila Bela da Santíssima Trindade (MT), o nome de cidade mais comprido do Brasil (28 letras; 12 cidades têm só 3, como Itu, Ubá e Icó), 1ª capital de MT (1752), 16.774 hab. | "Você sabe qual cidade do Brasil tem o nome mais comprido?" + ladrilhos de letras virando na revelação com "é...", voz Talis | | | |
| 2026-12-21 18:00 | [formato a: ranking] Maiores cidades do Nordeste: 1º Fortaleza 2.428.708, 2º Salvador 2.417.678 (diferença 11.030), 3º Recife 1.488.920, 4º São Luís 1.037.775, 5º Maceió 957.916; em 2010 Salvador liderava por 223.471; Fortaleza é a 4ª do Brasil | "Você sabe qual é a maior cidade do Nordeste?" + prédios crescendo com a população, revelação com "é...", voz Talis (substituído no mesmo dia pela versão no formato novo: 2026-12-21_maiores_cidades_nordeste_formato_novo.mp4) | | | |
| 2026-12-22 18:00 | [formato b: curiosidade] Cabaceiras (PB), a "Roliúde Nordestina": considerada a cidade onde menos chove no Brasil, mais de 50 filmes e séries gravados (inclusive O Auto da Compadecida, 2000), ~190 km de João Pessoa, 5.335 hab. (IBGE 2022), letreiro estilo Hollywood desde 2007 | "Você sabe qual cidade do Brasil é chamada de Hollywood do sertão?" + revelação com "é...", voz Talis, 1º vídeo no formato novo (cenários + personagens + legenda no vídeo todo) | | | |
| 2026-12-23 18:00 | [formato a: ranking] As 5 maiores cidades do Sul (IBGE, Censo 2022; 1.191 municípios, 29.937.706 hab.): 1º Curitiba 1.773.718, 2º Porto Alegre 1.332.845, 3º Joinville 616.317, 4º Londrina 555.965, 5º Florianópolis 537.211 (capital de SC atrás de 2 cidades do interior; Curitiba > as 3 juntas: 1.709.493) | "Você sabe qual é a maior cidade do Sul do Brasil?" + revelação com "é...", voz Talis, formato novo | | | |

VOZ ESCOLHIDA: Talis (ElevenLabs, voice_id E9a8LlXPNWtyvvSoZzrb, eleven_v4) — regra fixa do dono desde 15/12/2026.
Fonte do vídeo 8: SIDRA 4709 (Censo 2022, 5.570 municípios, total 203.080.756 conferido; números revisados do IBGE); Censo 2010 Salvador 2.675.656 e Fortaleza 2.452.185 (CNN Brasil, Bahia Notícias); Fortaleza ultrapassou Salvador: Diário do Nordeste, O Povo, Monitor Mercantil.

Fonte do vídeo 7: nomes e população dos 5.570 municípios pela SIDRA 4709 (Censo 2022; total 203.080.756 conferido), letras contadas em código; 1ª capital de MT em 1752 e troca para Cuiabá em 1835: IBGE Biblioteca (histórico de Cuiabá), Assembleia Legislativa de MT e Wikipédia; fronteira com a Bolívia: Assembleia Legislativa de MT e Wikipédia.

Fonte do vídeo 6: IBGE Censo 2022, SIDRA tabela 4714 variável 614 (densidade dos 5.570 municípios, ranking em código); média do Brasil 203.080.756 / 8.510.417,771 km² = 23,86; conferido em ibge.gov.br/cidades-e-estados (Taboão 13.416,81) e Gazeta SP.

Fonte do vídeo 5: IBGE PPM 2025, SIDRA tabela 3939 (bovinos por município, ranking conferido em N, NE, S e CO: 1º São Félix do Xingu 2.730.818, 2º Corumbá 2.154.749, 3º Porto Velho 1.678.295), Censo 2022 tabela 4709 (65.418 hab.), área malhas v3 (84.213 km²); Agência IBGE Notícias (liderança desde 2014) e Gazeta do Povo (maior que a Holanda).
REGRA DO GANCHO (17/12): "Você sabe...", nunca "Você sabia".

Fonte do vídeo 4: https://apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/all (contagem de municípios por UF em código, total 5.570) e mapa servicodados.ibge.gov.br/api/v3/malhas/paises/BR?intrarregiao=UF

Fonte do vídeo 3: UFRGS (Matte et al., Clin Biomed Res 2019, seer.ufrgs.br/hcpa/article/view/90838; dissertação lume.ufrgs.br/handle/10183/33247), Correio Braziliense (cbradar, cidade com o maior número de gêmeos), IBGE (Censo 2022 tabela 4709: 6.294 hab.; mesorregião Noroeste Rio-grandense; malha RS v3).
PADRÃO VISUAL (aprovado pelo dono em 21/12/2026, vale para TODOS os vídeos a partir de agora): base de código cidades/code/09_formato_novo_base (lib.py = cenários e personagens desenhados com cairo; gen.py = cenas da amostra de 21/12, refeita nesse formato e postada no lugar da antiga). O vídeo INTEIRO tem cenário e personagens: cidade vista de cima com carros andando, ruas, praias, casarões, pontos conhecidos de cada cidade, pessoas andando, apontando, com balão de fala, comemorando, multidão no suspense. Os dados (cartão com posição, nome, número subindo, mini mapa, mapa, colunas/gráfico, pódio) entram POR CIMA dos cenários quando precisa mostrar o número. Câmera sempre se mexendo devagar (zoom/pan) e troca de cena com transição de círculo (nada de corte seco). LEGENDA EM TODO O VÍDEO, palavra por palavra (3 palavras por vez, a falada em amarelo), Anton ~80 px, centro em y=1420, com faixa escura translúcida atrás (DARK, 55%) da largura toda. Pedido do dono: legenda no vídeo todo, menor que a antiga de 100 px, e com a faixa escura. REGRA DA LEGENDA (22/12): um bloco de legenda NUNCA junta o fim de uma frase com o começo da outra (nada de "SALVADOR. MAS"): cada frase é dividida em blocos de 3 palavras e, se sobrar 1 palavra, ela entra no bloco anterior (ex.: "MUITA GENTE CHUTA SALVADOR." e depois "MAS O ÚLTIMO"). Já está no caption() do gen.py base.
Fonte do vídeo 10: IBGE SIDRA 4709 (Cabaceiras-PB 5.335 hab., Censo 2022); cidade onde menos chove: Jornal da Paraíba (2022), Brasil de Fato, Estado de Minas, Correio Braziliense; +50 produções: Canal Rural (52 até 2019), Melhores Destinos, Brasil de Fato; O Auto da Compadecida gravado lá: Jornal da Paraíba e Correio Braziliense; ~190 km de João Pessoa: Melhores Destinos e Correio Braziliense; letreiro de 2007: Correio Braziliense e UAI.
FORMATOS: a = ranking (IBGE), b = curiosidade de uma cidade; nunca o mesmo formato dois dias seguidos.
Fonte do vídeo 2: https://apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/all (capitais conferidas em servicodados.ibge.gov.br/api/v1/localidades/municipios)
Fonte do vídeo 1: https://apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/all
