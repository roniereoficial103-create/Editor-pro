# Editor Pro

Projeto do Daniell Santtos (@roniereooficial) — editor de vídeo autônomo.

## Objetivo
Um editor que trabalha sozinho: recebe o vídeo (ou um tema) e devolve editado/gerado
no estilo das referências do Daniell, sem ele montar nada na mão.

## Estilos de referência (seguir à risca)
1. **Vanta Motions (kinetic typography)** — fundo preto/branco alternando, frase pequena
   à esquerda acumulando palavra a palavra, ponto laranja viajando sobre a frase,
   círculo de transição, marca construindo letra a letra com play no "O", lockup final.
2. **Editorial Verde** — fundo papel #F1EDEC, apoio pequeno, palavra-chave gigante em
   serifada itálica verde #08794F com blur-in, círculo pontilhado, brilhos, cartão polaroid,
   imagens geradas (fachada ilustrada animada).
3. **Ágil V13** — Jost maiúscula espaçada + Bodoni Moda Bold, branco/azul-claro,
   fundo estúdio azul, fecho em círculo com CTA.

## Regras
- Dinâmica sempre: nada parado — câmera em push-in, palavras deslizando com overshoot,
  cenas curtas, transições com punch.
- Gerar as próprias imagens (ilustração por código); não depender de upload.
- Texto sempre cabe na tela; rosto livre quando houver pessoa.
- Mostrar prévia antes de pedir teste; versão visível na página (cache).

## Estado atual
Versão web em https://roniereoficial103-create.github.io/EDITOR-DE-VIDEOS/
(repositório EDITOR-DE-VIDEOS). Este repositório é a evolução profissional.

## Código incluído neste repositório
- `index.html` — gerador web v21 (Vanta + Editorial Verde, imagens geradas por código,
  câmera em push-in com pan, ilustração diferente por cena). É a versão mais recente,
  ainda não publicada no site do EDITOR-DE-VIDEOS.
- `editor.py` — pipeline CLI (transcrição, legendas, plaquinhas, motions).
- `estilo.md` e `referencia/` — bíblia de referência, guia V13, inventário da pasta
  "Refrrencia de vido", mapa de efeitos e Motion Editorial Verde. Ler antes de codar.

## Pendência conhecida (22 dez 2026)
Daniell achou a geração pouco dinâmica e pouco parecida com o vídeo de referência.
A v21 ataca isso (push-in/pan, cenas curtas, palavra deslizando). Conferir frames
renderizados contra a referência antes de pedir novo teste a ele.

## Novos módulos de agentes
- `agents.py`: orquestra nove agentes com dependências, paralelismo e estados reais de execução.
- `media.py`: operações FFmpeg/FFprobe para cortes, filtros de cor, áudio e prévias 4K.

Requisitos: Python 3.10+, FFmpeg e FFprobe. Os executores de IA, integração Drive, composição de motions, interface e testes de ponta a ponta ainda precisam ser integrados. Não publicar credenciais ou vídeos de clientes neste repositório público.
