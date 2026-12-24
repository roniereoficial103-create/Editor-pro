# Editor Pro — site independente

Esta pasta contém a interface web estática do Editor Pro. Ela não usa nem depende do site Agil.

## Publicar gratuitamente com GitHub Pages

1. Abra as configurações do repositório `roniereoficial103-create/Editor-pro`.
2. Entre em **Pages**.
3. Em **Build and deployment**, selecione **Deploy from a branch**.
4. Escolha a branch `feat/editor-pro-pages-site` e a pasta `/site`.
5. Salve. O GitHub mostrará o endereço publicado quando concluir a implantação.

## Limitação atual

GitHub Pages hospeda somente arquivos estáticos. A interface permite escolher e pré-visualizar um arquivo localmente, mas não processa nem exporta vídeos. Para isso, será necessário conectar o motor Python/FFmpeg do projeto a um serviço de execução separado.