# Estilo de edição

Base oficial: pasta de referência **“Ágil — V13 aprovada e referências de
edição”** (Drive do Daniell, aprovada em 18/dez/2026). Guia e mapa de
efeitos copiados em [`referencia/`](referencia/). A animação de logo
(`Agil_Logo_V10_60fps.mp4`) e a faixa de efeitos (`Agil_SFX_V13.wav`)
ficam no Drive — são binários e não entram neste repositório.

## Referência V13 (Ágil Soluções Visuais)

- **Formato vertical** 1080×1920 (exportação 4K 2160×3840, 30 fps;
  prévia 720×1280). Logo isolada 1080×1920 a 60 fps.
- **Ritmo**: retirar pausas nas explicações sem cortar sílabas.
- **Legendas**: Jost Regular em **caixa alta** nas falas de apoio;
  palavras principais em **Bodoni Moda Bold / Bold Italic**;
  **branco com azul-claro** e sombra discreta; linhas próximas,
  leitura confortável no celular. Na abertura, alternar a profundidade
  das legendas com a apresentadora; palavra-chave (ex.: FACHADA) atrás
  da cabeça, **rosto sempre livre**.
- **Chamada final** (quadro 1080×1920): “Converse com a” em 54 px e
  “nossa equipe” em até 157 px, centros em y 1165 e 1275. Ajustar a
  largura antes de reduzir o tamanho. Em 4K, dobrar as medidas.
- **Mapa da montagem** (vídeo de referência, ~28,7 s): apresentadora e
  convite (0–4 s) → fachadas sobre fundo azul (4–6 s) → montagem em
  camadas (6–11 s) → detalhes/manutenção (11–16 s) → marca e confirmação
  (16–20 s) → pedido de orçamento (20–23,6 s) → encerramento com o
  círculo da Ágil (23,6–28,67 s).
- **Cor**: corrigir material log antes de finalizar; pretos sem manchas
  roxas; pele aquecida com moderação, textura preservada; apresentadora
  ajustada separadamente do fundo. A LUT `film.cube` é do material
  original — não reaplicar no vídeo pronto.
- **Logo**: animação aprovada de 5 s (`Agil_Logo_V10_60fps.mp4`); letras
  entram por três pontos, giram e desaceleram juntas; centro aparece
  ~1,7 s e vira o “a”; acento entra em arco de 2,57 a 3,57 s; ~1,3 s de
  leitura. Em montagem a 30 fps, velocidade normal, sem quadros repetidos.
- **Áudio/SFX**: faixa estéreo 48 kHz alinhada ao quadro zero; não somar
  efeitos duas vezes. Mapa de efeitos em
  [`referencia/Mapa_Efeitos_V13.csv`](referencia/Mapa_Efeitos_V13.csv)
  (swish, pop, press, flip, lock, slide, click, soft, thud — referências
  Maxterz e Vanta). O movimento da imagem decide cada entrada.
- **Entrega**: conferir no celular leitura das legendas, clareza da fala,
  encaixe das peças e fluidez do encerramento.

## Regras gerais (validadas com o Daniell)

- **Nada de palavra gigante por cima do falante.** Texto nunca cobre o rosto.
- **Plaquinha de nome**: quando o nome de uma pessoa é falado, entra a
  plaquinha no terço inferior (barrinha de cor + nome branco bold, sombra
  suave, sem caixa), slide-in lateral com easeOutBack (overshoot leve),
  segura ~2,4 s e sai deslizando com fade. Alterna os lados a cada nome.
- **Legendas curtas** (até ~4 palavras), sincronizadas com a fala, pop-in
  rápido. Uma ideia a cada 3–4 segundos.
- **Punch-ins** suaves (~1,25x por ~2 s) para dar ritmo sem cortar a fala.
- **Paleta neutra + uma cor de destaque** (padrão: teal `#00A9CE`;
  legendas V13: branco + azul-claro).
- **Voz na frente**; trilha e efeitos por baixo, sem competir com a fala.
- Cortes seguem a fala, não a batida da música.

## O que foi rejeitado (não repetir)

- Vertical com fundo desfocado a partir de vídeo horizontal (sem pedido).
- Palavra gigante sobre o peito/mão do falante.
- Motions genéricos sem sincronia com a fala.
- Som refeito sem aprovação (a V12 foi descartada pelo som — preservar
  voz e trilha aprovadas quando o pedido for só de efeitos).

## Referência editorial (vídeo do Premiere, 22 dez 2026)
- Tipografia mista no centro da tela: apoio fino minúsculo + palavra-chave gigante bold minúscula + fecho em script (Great Vibes) quando curto.
- Números com contagem animada (ex.: 0 → 520K).
- Light leak laranja/vermelho como transição entre ideias.
- Punch-in a cada troca de legenda; palavra-chave gigante no topo com blur/overshoot e wipe.
- Implementado no site v5 (index.html).

## CUTIVA V23 (estudado 22 dez 2026)
- Catálogo: mask reveal, underline reveal, keyword pop/settle, chapter card, word-by-word.
- House style: fundo #0B0D0A, texto #F4F5F2, accent #C6FF00, Outfit heavy + itálico; entry 260ms, settle 340ms, smoothstep, overshoot sutil.
- Regras: rosto livre, máx. 2 famílias tipográficas, 1 ideia por tela, movimento acompanha a fala.
- Gerador web v8: estilo V13 Ágil (Jost maiúscula espaçada + Bodoni Moda Bold branco/azul-claro, fundo estúdio azul, mask reveal, underline, fecho em círculo com CTA, SFX swish/pop/lock sintetizados).
