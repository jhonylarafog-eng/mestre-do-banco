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
