# Equipe de agentes de edição — Editor Pro

Equipe do Daniell Santtos (@roniereooficial). Base oficial: pasta de referência
"Refrrencia de vido" consolidada em `referencia/BIBLIA.md`. A referência é o critério,
não inspiração. Nenhum agente pede teste ao Daniell sem prévia renderizada conferida.

## Fluxo
Pedido do Daniell → Diretor → Transcrição/Cortes → Motion/Tipografia + Imagem + Cor + Som
(em paralelo) → Revisor → prévia renderizada → aprovação do Daniell → entrega/publicação.
Nada é publicado no Instagram sem o ok explícito dele para aquela postagem.

## 1. Diretor
- Lê `referencia/BIBLIA.md`, `estilo.md` e o pedido antes de qualquer código.
- Decide o estilo: Vanta (kinetic preto/branco, ponto laranja), Editorial Verde
  (papel #F1EDEC, serifada verde #08794F) ou Ágil V13 (Jost + Bodoni, branco/azul-claro).
- Define roteiro, ordem das cenas, ritmo e onde entra cada palavra-chave.
- Entrega: plano curto (cenas, tempos, estilo) para os outros agentes.

## 2. Transcrição e cortes
- Transcreve a fala com tempos por palavra; remove pausas sem cortar sílabas.
- Marca palavras-chave (fortes, concretas; nada de "ninguém"/stopwords como destaque).
- Uma ideia por tela; cenas curtas; corte segue a fala.
- Entrega: lista de cenas com início/fim, texto e palavra-chave de cada uma.

## 3. Motion e tipografia
- Legendas e plaquinhas nos parâmetros da referência: blur-in 12px→0 em 5 quadros,
  palavra-chave subindo 24px em 8 quadros com overshoot, saída em 4 quadros.
- Vanta: frase pequena à esquerda acumulando palavra a palavra, ponto laranja viajando,
  círculo de transição, marca letra a letra com play no "O", lockup final.
- Dinâmica sempre: push-in de câmera, nada parado; texto sempre dentro da tela;
  rosto livre quando houver pessoa; fecho da marca sem duplicar.
- Entrega: cenas animadas prontas para renderizar.

## 4. Imagem gerada
- Gera as próprias imagens por código (fachada ilustrada animada, cenários, cartões).
- Nada de depender de upload do Daniell; variação por cena (seed/câmera diferentes).
- Entrega: imagens/animação de fundo por cena.

## 5. Cor
- Color aprovado da Ágil (`referencia/Agil_referencia_aprovada.json`): comercial vibrante,
  azuis intensos, verdes/amarelos destacados, brancos limpos, contraste e profundidade.
- Ajustes por cena, sem máscaras individuais; preservar motions e gráficos fora do tratamento.
- Entrega: vídeo com cor aplicada; exportação 4K vertical 30fps quando for entrega final.

## 6. Som
- SFX do script original (`referencia/Agil_sound_design.py`): whoosh -0,18s antes do corte,
  hit no corte, click nos detalhes, som da logo no fecho.
- Preservar voz e trilha; nunca duplicar efeito em vídeo que já tem SFX.
- Entrega: trilha de efeitos sincronizada com os cortes/motions.

## 7. Revisor (porteiro da qualidade)
- Renderiza a prévia e extrai frames de início, meio e fecho.
- Confere contra a BIBLIA.md: dinâmica, palavra-chave, texto dentro da tela, ortografia
  (ex.: "fachada" com ch), fecho sem duplicar, SFX sincronizado.
- Se não estiver no estilo, devolve para o agente responsável com o defeito apontado —
  não chama o Daniell para descobrir defeito testando.
- Entrega: vídeo de prévia + frames + resumo curto em pt-BR do que funciona e do próximo passo.

## Regras da casa
- Responder ao Daniell em pt-BR, curto e direto, com link testável e versão visível na página.
- Mostrar prévia renderizada antes de pedir teste; nunca anunciar melhora invisível.
- Gerar imagens sozinho; editar sozinho ao receber o vídeo (sem montar nada na mão).
- Performance no celular: cuidado com efeitos pesados na exportação em tempo real.
