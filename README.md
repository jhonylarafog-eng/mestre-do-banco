# papodemundo_ - fábrica de vídeos (Instagram Reels, 9:16)

Branch só de mídia e código dos vídeos da página @papodemundo_. Não faz parte do app deste repositório.

- videos/: vídeos finais (mp4). O link bruto (raw.githubusercontent.com/<dono>/<repo>/papodemundo-media/videos/<arquivo>) é o que o Metricool/Picsart puxa.
- code/video1_mosca, code/video2_cerebro: geradores completos (desenho com PIL, voz via Speko, SFX/música em numpy, mux com ffmpeg). Cada pasta: gen.py (personagens + cenas + render), audio.py (mix), timeline.py (cenas e legendas), tr.py (tempo das palavras com faster-whisper).
- Para um vídeo novo: copie code/video2_cerebro, troque as falas (timeline.py), reescreva as cenas em gen.py, gere as vozes, rode tr.py, gen.py video, audio.py e junte com ffmpeg.

## Voz por vídeo
Regra do dono: vozes brasileiras (A: Caio/Luana) por padrão. Sotaque de Portugal (B: Cartesia) só em 1 a cada 4 vídeos — só use B se os 3 vídeos anteriores desta lista foram A.

- 2026-12-07 | mosca | B
- 2026-12-07 | cerebro_3am | B
- 2026-12-08 | celular (E se você fosse o seu celular?) | A (narração Luana, celular Caio)
