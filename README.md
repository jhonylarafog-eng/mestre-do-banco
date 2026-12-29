# Aprova ou Cai

Jogo de navegador: você é o presidente e tenta aprovar qualquer lei. Personagens e partidos são inventados.

- `publico/`: o jogo (`dados.js` tem personagens e falas, `motor.js` as regras, `arcos.js` as consequências da ameaça, `analise.js` calcula a dificuldade, `online.js` conta e ranking, `tela.js` as telas).
- `servidor.js`: Node 22, sem dependências. Contas e ranking em SQLite dentro do volume `/data`.
- `BLOQUEADOS` (variável no Railway): apelidos escondidos do ranking, separados por vírgula.
- O serviço do Railway publica sozinho a cada mudança neste ramo.
