# Bíblia de referência — pasta "Refrrencia de vido" (estudo completo, 22 dez 2026)

Toda edição/geração deste projeto segue esta pasta. Resumo do que há nela e como usar.

## 1. Ágil V13 aprovada (governa o trabalho da Ágil)
- Vertical 2160×3840 30fps (prévia 720×1280). Apresentadora + hook 0–4s; fachadas 4–6s; construção em camadas 6–11s; detalhes 11–16s; marca/confirmação 16–20s; orçamento 20–23,6s; outro círculo 23,6–28,67s.
- Legendas: apoio **Jost Regular MAIÚSCULA espaçada**, palavra-chave **Bodoni Moda Bold/Italic**, branco com azul-claro, sombra discreta, linhas juntas, leitura confortável no celular. Palavra-chave atrás da cabeça, rosto livre.
- CTA final: "Converse com a" 54px + "nossa equipe" até 157px (canvas 1080×1920).
- Logo: letras entram de 3 pontos, giram e desaceleram juntas; centro vira "a" ~1,7s; arcos 2,57–3,57s; ~1,3s de leitura.
- SFX (mapa CSV): swish, pop, press, flip, soft, lock, slide, click, thud — movimento da imagem decide cada entrada; nunca duplicar efeitos.
- Cor: corrigir log antes; pretos sem manchas roxas; pele quente moderada com textura; apresentadora separada do fundo; LUT film.cube só no bruto.
- Ritmo: tirar pausas sem cortar sílabas; alternar profundidade da legenda com a apresentadora.

## 2. Legendas e Planos (guia técnico + parâmetros)
- Montagem pela fala: 1 ideia por vez, 2–6 palavras, 1 palavra forte por grupo; apoio primeiro, destaque no ataque da sílaba forte, complemento fecha.
- Três tratamentos: **Exterior** (apoio branco 42–48px, destaque caixa alta 88–120px lilás #D7B9FF ou azul #BADBFF, faixa 12–24% da altura, acima do cabelo); **Interface** (apoio quase preto, destaque laranja); **Estúdio** (destaque no peito 61–65%, Inter Tight 800, 112–136px, gradiente #FFAB68→#EB581C, apoio branco 600 à esquerda, complemento à direita abaixo, largura ≤82%).
- Movimento 30fps: entrada com **blur 12px → 0 em 5 quadros**; estúdio sobe **24px em 8 quadros** desacelerando; complemento 3 quadros depois; segurar ≥6 quadros; **saída em 4 quadros**.
- Camadas V1–V5: vídeo base → título grande atrás → pessoa com máscara rastreada → elementos na frente → legenda independente do zoom.
- Ritmo: plano aberto apresenta, fechado explica, interface prova, estúdio conclui. Zoom 100–104% com fundo 100–102% e legenda fixa.
- Aprovação: exportar 3 quadros antes da montagem completa; conferir máscara, rosto livre, halo, ortografia.

## 3. Cor Sony/Ágil (estudo)
- Ordem: exposição/WB → contraste → power window (escurecer distração) → look (turquesa + pele quente) → pele isolada → céu/fundo → HSL seletivo dos azuis → bloom só nas altas luzes → sharpen por último. Preservar o azul da marca; gráficos fora do tratamento.

## 4. CUTIVA V23 (biblioteca de códigos)
- Catálogo: mask reveal, underline reveal, keyword pop/settle, chapter card, painel, word-by-word, easing suave.
- House style: fundo #0B0D0A, texto #F4F5F2, accent #C6FF00, Outfit heavy + itálico; entrada 260ms, settle 340ms, smoothstep, overshoot sutil.
- Regras: rosto livre; máx. 2 famílias tipográficas; 1 ideia por tela; movimento acompanha fala/gesto/corte; profundidade discreta.
- Áudio: voz antes da trilha, ducking, SFX reforça ação (não preenche tudo), conferir no celular.

## 5. Motion Editorial Verde v1
- Paleta: verde #08794F, luz #32D68A, tecido #073D30, papel #F1EDEC, preto #0B090D, marca #DA704F.
- Fontes: apoio Jost/Inter/Manrope/Montserrat; display Instrument Serif/Bodoni Moda/Cormorant/Playfair.
- Camadas de legenda: apoio 44–56px → destaque 145–220px → fecho; blur 12–22px, ease-out, quadros de palavra 4–8.

## 6. Reels de referência salvos (ritmo/retenção)
- Hook, timing e ideia importam mais que copiar transição; estilo é o que as pessoas notam.
- Termos de motion (easy/ease, overshoot, anticipation) — animação não parecer amadora.
- Edição assistida por IA (Claude): camadas, transições e som sincronizados à fala.
- Color grading cinematográfico (pasta Color/Dehancer): relighting, golden hour, clima.
- Valor primeiro: guia/link útil gera interação e marcas pagam.

## Regra de uso
V13 governa Ágil (legenda/cor/logo/SFX/entrega). Legendas e Planos governa parâmetros de movimento e tratamentos. CUTIVA governa técnica e easing. Editorial Verde governa design de camadas quando o cliente pede verde/editorial. Cor Sony governa ordem do grade. Reels governam hook/ritmo. Toda peça nova precisa da aprovação do Daniell antes de publicar.

## Atualização 23 dez 2026 — arquivos novos na pasta
- `Agil_referencia_aprovada.json`: color aprovado "Agil_Color_Vibrante_4K.mp4" — comercial vibrante, azuis intensos, verdes/amarelos destacados, brancos limpos, contraste e profundidade; ajustes por cena, sem máscaras individuais; preservar motions; exportação 4K vertical 30fps. Parâmetros numéricos originais não recuperados (referência descritiva).
- `Agil_sound_design.py`: script ORIGINAL de SFX recuperado (48kHz estéreo, 37,83s): whoosh (bandpass 350–6500Hz), hit grave, click, tool e logo; entradas mapeadas por segundo (whooshes -0,18s antes dos cortes, hits nos cortes, clicks nos detalhes, logo em 35,367s). Preservar voz e trilha; nunca duplicar SFX em vídeo final que já tem efeitos.
