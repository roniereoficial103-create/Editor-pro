# Editor Pro

Projeto de editor de vídeo autônomo. Recebe vídeos brutos e referências e produz uma edição profissional por meio de um pipeline próprio.

## Estilo padrão: Colagem editorial estática

O perfil padrão é **static-editorial**: colagem vertical, fundo preto texturizado, recortes de papel rasgado, contraste preto/branco/vermelho, apresentador em destaque, imagens de apoio em preto e branco e tipografia editorial forte. Motion e animações ficam desativados por padrão.

Para habilitar motions em um job, isso precisa ser uma decisão explícita de configuração. A aprovação editorial continua humana.

## Arquitetura de agentes

- `agents.py`: orquestrador e dependências.
- `agent_runtime.py`: executores concretos.
- `static_art_direction.py`: perfil visual estático e briefs por cena.
- `static_graphics.py`: renderização Pillow de overlays editoriais estáticos (textura periférica, papel rasgado, rótulos e acentos vermelhos).
- `run_agents.py`: entrada CLI e relatório.
- `speech_edit.py` / `timeline.py`: transcrição, cortes e remapeamento de legendas.
- `director.py` / `source_analysis.py` / `reference_analysis.py`: análise e planejamento.
- `assembly.py` / `finishing.py`: montagem e finalização.
- `motion_generator.py` / `motion_layers.py` / `remotion/`: motions opcionais.
- `caption_render.py`: legendas sincronizadas.
- `quality.py`: verificação técnica; aprovação editorial humana permanece separada.

## Fluxo

1. Referências são analisadas.
2. Diretor planeja a narrativa e os cortes.
3. Diretor de arte estático cria um brief por cena.
4. Cortes, cor, som, legendas e motion opcional são preparados.
5. Montagem renderiza o master.
6. Revisor técnico gera prévia e relatório.

**Renderização estática:** a montagem agora aplica um overlay gráfico PNG por corte, com textura discreta nas bordas, placa de papel rasgado, identificação editorial e acentos vermelhos. O overlay é uma camada estática, sem keyframes, zooms ou animações. O apresentador continua sendo o vídeo original; esta etapa ainda não faz remoção automática de fundo, recorte de pessoa nem busca de imagens de apoio. Esses recursos precisam de módulos próprios e revisão visual.

## Requisitos

- Python 3.10 ou superior.
- FFmpeg e FFprobe no PATH.
- Node.js e npm para Remotion, somente se motions forem habilitados.
- Dependências Python: `pip install -r requirements.txt`.
- Variáveis `EDITOR_AI_API_KEY` e `EDITOR_AI_MODEL`; opcionalmente `EDITOR_AI_URL`.

Não coloque chaves de API no repositório.

## Execução local

Os vídeos de referência externos são opcionais. Sem essa pasta, o agente usa apenas os dois bancos de conhecimento aprovados e inspeciona os vídeos-fonte fornecidos. Se você passar `--references`, a pasta deve conter vídeos `.mp4`, `.mov`, `.mkv` ou `.webm`.

```bash
python run_agents.py video1.mp4 video2.mp4 \
  --references ./referencias \
  --output ./saida \
  --instructions "Colagem editorial estática, preservar a fala e manter o apresentador em destaque"
```

O perfil estático é o padrão. `--references ./referencias` é opcional. `--enable-motion` habilita layers de motion explicitamente; não use motions como substituto do renderizador de colagem estática. O pipeline exige `EDITOR_AI_API_KEY` e `EDITOR_AI_MODEL` para análise e planejamento.

## Segurança e validação

Credenciais são lidas do ambiente de execução. Não registre tokens, chaves ou conteúdo sensível nos logs. Execute os testes com `python -m unittest discover -s . -p 'test_*.py'`. O pipeline completo ainda exige testes com mídia real e revisão humana.
