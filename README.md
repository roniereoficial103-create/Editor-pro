# Editor Pro

Projeto de editor de vídeo autônomo. O objetivo é receber vídeos brutos e referências e produzir uma edição profissional por meio de um pipeline próprio, sem depender de CapCut, Premiere ou DaVinci.

## Estilos de referência

1. **Vanta Motions (kinetic typography)** — fundos preto/branco alternados, frase pequena à esquerda acumulando palavra a palavra, ponto laranja, círculo de transição, marca construída letra a letra e lockup final.
2. **Editorial Verde** — fundo papel #F1EDEC, palavra-chave serifada itálica verde #08794F, blur-in, círculo pontilhado, brilhos, cartão polaroid e imagens geradas.
3. **Ágil V13** — Jost maiúscula espaçada + Bodoni Moda Bold, branco/azul-claro, fundo estúdio azul e CTA.

Regras editoriais: movimento contínuo, push-in, palavras com overshoot, cenas curtas, transições com punch, texto legível e rostos livres.

## Arquitetura

- `agents.py`: orquestrador dos nove agentes e dependências.
- `agent_runtime.py`: executores que conectam agentes aos módulos reais.
- `run_agents.py`: entrada CLI para iniciar um job e salvar `agent-report.json`.
- `speech_edit.py` / `timeline.py`: transcrição, intervalos de fala, validação de cortes e remapeamento de legendas.
- `director.py` / `source_analysis.py` / `reference_analysis.py`: análise visual e planejamento editorial.
- `assembly.py` / `finishing.py`: montagem, LUT e mixagem de áudio.
- `motion_generator.py` / `motion_layers.py` / `remotion/`: geração e composição de motion graphics.
- `caption_render.py`: legendas sincronizadas.
- `quality.py`: verificação técnica do arquivo exportado; aprovação editorial humana continua separada.

## Requisitos

- Python 3.10 ou superior.
- FFmpeg e FFprobe disponíveis no PATH.
- Node.js e npm para renderização Remotion.
- Dependências Python instaladas com `pip install -r requirements.txt`.
- Dependências Remotion instaladas em `remotion/` com `npm install`.
- Variáveis de ambiente `EDITOR_AI_API_KEY` e `EDITOR_AI_MODEL`. Opcionalmente, `EDITOR_AI_URL` para um endpoint compatível com a API Chat Completions.

O runtime usa um provedor de IA compatível com Chat Completions para planejamento e análise visual. Não coloque chaves de API no repositório.

## Execução local

As referências precisam estar em uma pasta local com vídeos `.mp4`, `.mov`, `.mkv` ou `.webm`. A integração com Google Drive ainda não está implementada neste runtime.

Exemplo:

```bash
python run_agents.py video1.mp4 video2.mp4 \
  --references ./referencias \
  --output ./saida \
  --instructions "Edição dinâmica, preservar a fala e seguir o estilo Editorial Verde"
```

Opções:
- `--lut caminho/grade.cube`: LUT opcional.
- `--music caminho/trilha.mp3`: trilha opcional.
- `--horizontal`: exporta em 3840x2160 em vez de vertical 2160x3840.
- `--no-motion`: desativa a geração automática de motion.
- `--no-captions`: desativa a renderização das legendas.

Saídas esperadas em `--output`: `assembly.mp4`, `finished.mp4`, `master.mp4`, `preview.mp4`, assets de motion e `agent-report.json`, conforme os recursos habilitados.

## Estado e limitações

O código dos nove executores e da CLI está no repositório, mas isso não significa que o pipeline esteja validado de ponta a ponta. Ainda é necessário instalar dependências, configurar o provedor de IA, executar com mídia real e corrigir falhas encontradas nos renders. A checagem técnica não substitui revisão editorial humana.

A análise de referências e dos vídeos de origem usa amostras de frames estáticos; não deve ser interpretada como análise completa de movimento contínuo ou áudio das referências.

A interface web, a integração autenticada com Drive, a execução em nuvem e os testes end-to-end ainda precisam ser integrados. Não publique credenciais nem vídeos de clientes neste repositório.
