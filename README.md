# Editor Pro

Projeto de editor de vídeo autônomo. Recebe vídeos brutos e produz uma edição profissional por meio de um pipeline próprio.

## Estilo padrão: Colagem editorial estática

O perfil padrão é **static-editorial**: colagem vertical, fundo preto texturizado, recortes de papel rasgado, contraste preto/branco/vermelho, apresentador em destaque, imagens de apoio em preto e branco e tipografia editorial forte. Motion e animações ficam desativados por padrão.

## Arquitetura de IA

O projeto separa os agentes da origem da inteligência:

- **ChatGPT (principal, quando executado dentro de uma integração anfitriã):** a aplicação anfitriã registra a ponte com `register_chatgpt_bridge()` e fornece a função de planejamento. Isso não reutiliza a assinatura do ChatGPT nem transforma esta conversa em uma API.
- **Contas auxiliares:** provedores compatíveis com a API Chat Completions podem ser configurados como contas nomeadas, cada uma com sua própria URL, modelo e chave.
- **Fallback independente:** o modo `openai_compatible` usa as variáveis genéricas já existentes.
- As contas auxiliares só são usadas quando selecionadas explicitamente em `EDITOR_AI_PROVIDER`. Não há envio automático para várias IAs.
- Chaves ficam no ambiente/gerenciador de segredos do host, nunca no repositório.
- Todos os resultados continuam sujeitos às regras dos dois bancos de conhecimento aprovados, às validações do projeto e à aprovação editorial humana.

Exemplo de conta auxiliar chamada `muse` (nomes são configuráveis):

```bash
EDITOR_AI_PROVIDER=account:muse
EDITOR_AI_ACCOUNT_MUSE_API_KEY=...
EDITOR_AI_ACCOUNT_MUSE_MODEL=...
EDITOR_AI_ACCOUNT_MUSE_URL=https://provider.example/v1/chat/completions
```

Para usar a ponte ChatGPT, a aplicação anfitriã deve executar algo equivalente a:

```python
from ai_provider import register_chatgpt_bridge
register_chatgpt_bridge(chatgpt_host_planner)
```

A função `chatgpt_host_planner(goal, context, frames)` deve retornar um dicionário de planejamento. O repositório, sozinho, não pode chamar a IA interna desta conversa: essa ligação precisa existir na aplicação que hospeda os agentes. Sem ela, selecionar `EDITOR_AI_PROVIDER=chatgpt` retorna um erro explícito, em vez de fingir que está conectado.

## Arquitetura de agentes

- `agents.py`: orquestrador e dependências.
- `agent_runtime.py`: executores concretos.
- `ai_provider.py`: roteador de provedores e ponte anfitriã.
- `agent_knowledge.py`: regras operacionais dos dois bancos aprovados.
- `editing_brain.py`: algoritmo central determinístico; define prioridades, política de evidências, perfil de edição, permissões de motion e etapas de aprovação antes de chamar o diretor de IA.
- `static_art_direction.py`: perfil visual e briefs por cena.
- `static_graphics.py`: renderização Pillow de overlays editoriais estáticos.
- `run_agents.py`: entrada CLI e relatório.
- `speech_edit.py` / `timeline.py`: transcrição, cortes e remapeamento de legendas.
- `director.py` / `source_analysis.py` / `reference_analysis.py`: análise e planejamento.
- `assembly.py` / `finishing.py`: montagem e finalização.
- `caption_render.py`: legendas sincronizadas.
- `quality.py`: verificação técnica; aprovação editorial humana permanece separada.

## Fluxo

1. Inspeção dos vídeos-fonte.
2. Cérebro de edição define estratégia, prioridades, perfil visual e permissões; o diretor planeja narrativa e cortes com a IA selecionada.
3. Diretor de arte cria briefs estáticos.
4. Cortes, cor, som e legendas são preparados; motion segue desativado.
5. Montagem renderiza o master.
6. Revisor técnico gera prévia e relatório.

A montagem estática usa overlays PNG por corte. O apresentador continua sendo o vídeo original; remoção automática de fundo, recorte de pessoa e busca de imagens de apoio ainda não estão implementados.

## Requisitos e execução

- Python 3.10 ou superior; FFmpeg e FFprobe no PATH.
- Dependências: `pip install -r requirements.txt`.
- Para execução standalone, configure um provedor API conforme acima.
- Os vídeos de referência externos são opcionais.

```bash
python run_agents.py video1.mp4 video2.mp4 --output ./saida \
  --instructions "Colagem editorial estática, preservar a fala e manter o apresentador em destaque"
```

## Interface local do Studio

Para abrir uma interface no navegador e enviar os vídeos ao pipeline:

```bash
python studio.py
```

Acesse `http://127.0.0.1:8765`. O Studio aceita vários vídeos, instruções editoriais e mostra o progresso das etapas. Os arquivos enviados ficam na pasta local `studio-data/`; o servidor recusa endereços de rede e foi pensado para uso local, não para exposição pública. Configure previamente o provedor de IA no ambiente. O Studio não conecta automaticamente esta conversa do ChatGPT nem armazena chaves no navegador.

Para mudar a porta: `python studio.py --port 9000`. Para escolher outra pasta de dados, defina `EDITOR_PRO_DATA`.

## Publicação gratuita como site (teste)

O repositório inclui `Dockerfile` e `render.yaml` para publicar o Studio como serviço web Docker no plano gratuito do Render. A configuração gratuita não inclui disco persistente.

1. Crie uma conta no Render e conecte o repositório GitHub.
2. Crie um Blueprint usando `render.yaml` e selecione a opção gratuita.
3. Defina `STUDIO_ACCESS_PASSWORD` e as credenciais do provedor de IA no painel de variáveis secretas. Nunca coloque essas chaves no GitHub ou nesta conversa.
4. O Render fornecerá um endereço HTTPS após a implantação.

**Limitações importantes do plano gratuito:** o serviço suspende após 15 minutos sem tráfego e pode levar cerca de um minuto para voltar. O sistema de arquivos é temporário: vídeos enviados e resultados podem desaparecer quando o serviço suspender, reiniciar ou for implantado novamente. Não use essa versão como arquivo permanente nem envie material insubstituível. O plano gratuito tem 512 MB de RAM; processamento de vídeos grandes ou longos pode falhar por falta de memória ou tempo. O plano é adequado apenas para testar com clipes pequenos. A disponibilidade e os limites podem mudar conforme as regras do Render.

A configuração prepara o deploy, mas não cria a conta nem publica o serviço automaticamente. A publicação exige que o usuário entre no Render e autorize a conexão com o GitHub.

## Segurança e validação

Não registre tokens, chaves ou conteúdo sensível nos logs. Execute `python -m unittest discover -s . -p 'test_*.py'`. Testes automatizados não substituem validação com mídia real e revisão humana.


## Abrir pelo GitHub Codespaces

O diretório `.devcontainer/` prepara um ambiente de desenvolvimento com Python 3.11, FFmpeg e as dependências do projeto. Para usar:

1. Abra o repositório no GitHub e selecione a branch `feat/static-editorial-agent-foundation`.
2. Clique em **Code** → **Codespaces** → **Create codespace on feat/static-editorial-agent-foundation**.
3. Aguarde a criação do ambiente e a instalação das dependências.
4. O Studio inicia na porta 8765. Na aba **Ports**, abra o endereço encaminhado do Editor Pro; mantenha a visibilidade da porta como **Private**.
5. Configure os segredos/variáveis do provedor de IA no ambiente Codespaces antes de iniciar trabalhos que dependam dele.

O Codespaces é um ambiente de desenvolvimento, não uma hospedagem permanente. O uso gratuito depende da cota incluída na conta GitHub e pode exigir habilitação de cobrança quando a cota acabar. O ambiente pode parar por inatividade. Os arquivos em `/tmp/editor-pro-data` são temporários e podem ser perdidos ao recriar o ambiente. Faça download dos resultados importantes antes de encerrar ou recriar o Codespace. O processamento de vídeo pode consumir rapidamente a cota disponível.
