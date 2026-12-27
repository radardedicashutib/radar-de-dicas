# Arquitetura neural própria de vídeo — decisão técnica

**Status: especificação aprovada para implementação; nenhum modelo neural foi treinado ou executado.**

## Objetivo do produto

Receber uma imagem real de produto e uma descrição comercial em português e gerar clipes verticais curtos com movimento temporal coerente. A primeira versão deve priorizar uma cena de 2–4 segundos, uma câmera simples e um único objeto/produto. Apresentadores humanos realistas, mãos complexas e interação física são metas posteriores, não capacidades presumidas.

## Decisão de arquitetura

Construir um modelo de difusão de vídeo latente condicionado por imagem e texto, com pesos inicializados aleatoriamente no primeiro treinamento do projeto. O código da arquitetura, treinamento, inferência e formatos de checkpoint ficará versionado neste repositório. Não usar Wan, Stable Video Diffusion, checkpoints de terceiros, APIs hospedadas ou downloads automáticos como núcleo do produto.

Pipeline conceitual:

1. **Codificador visual próprio**: transforma quadros de treino em representações latentes compactas. A primeira etapa de pesquisa deve validar um autoencoder de imagem/quadros; só depois avançar para compressão temporal.
2. **Codificador de texto próprio**: tokeniza instruções comerciais em português e aprende embeddings de condicionamento. Não depender de embeddings remotos.
3. **Condicionamento de referência**: codifica a foto do produto e injeta suas características no modelo espacial ao longo dos quadros. A referência e seu SHA-256 permanecem associados ao trabalho.
4. **Rede espaço-temporal**: blocos convolucionais/residuais para detalhe espacial e atenção temporal para movimento entre quadros. A rede recebe ruído latente, passo de difusão, texto e referência visual.
5. **Difusão e objetivo de treino**: treinar a predição de ruído em latentes de clipes reais, com schedule documentado e validação separada por sessão/origem.
6. **Decodificador próprio**: converte latentes previstos em quadros RGB; a montagem final e o mux de áudio continuam no FFmpeg local.
7. **Gates de qualidade**: verificar integridade da referência, resolução, duração, continuidade, artefatos, fidelidade visual do produto e MP4 final antes de liberar o arquivo.

## Fases de implementação

### Fase A — protótipo espacial mínimo
- Implementar autoencoder convolucional pequeno em PyTorch, com encoder, decoder e perdas documentadas.
- Treinar do zero em imagens autorizadas e medir reconstrução, uso de memória e tempo.
- Criar inferência e checkpoint local verificáveis.
- Critério de saída: reconstrução estável e reprodutível em dataset de teste separado.

### Fase B — movimento temporal
- Expandir o dataset para clipes com timestamps e grupos por sessão/origem.
- Implementar encoder/decoder temporal e atenção ao longo dos quadros.
- Treinar previsão/reconstrução de sequência curta.
- Critério de saída: movimento contínuo em clipes simples, sem depender de interpolação cosmética.

### Fase C — difusão latente condicionada
- Implementar schedule de ruído, timestep embedding, preditor espaço-temporal e sampler.
- Adicionar condicionamento por imagem do produto e texto.
- Treinar do zero; medir FVD ou métrica equivalente quando houver implementação confiável, além de revisão humana e testes de fidelidade.
- Critério de saída: geração real a partir de ruído, não apenas reprodução ou animação de uma imagem.

### Fase D — demonstração comercial
- Adicionar condicionamento de pose/ação e consistência de identidade.
- Construir dataset licenciado e consentido de mãos, pessoas e interações com produtos.
- Só anunciar apresentador realista depois de avaliação visual consistente.

### Fase E — produção
- Benchmark em hardware sob controle do projeto, monitoramento de VRAM e tempo, worker isolado, fila e exportação MP4.
- Integração de voz local em português e música com licença verificada é uma trilha separada; o modelo de vídeo não cria automaticamente esses áudios.
- Ativar a interface somente após testes ponta a ponta com arquivos reais.

## Dados e direitos

- Não usar imagens de clientes nem rostos identificáveis sem consentimento e base legal.
- Registrar origem, licença, consentimento, hash, grupo de captura e divisão de cada amostra.
- Separar treino, validação e teste por pessoa/sessão/origem para evitar vazamento.
- Não raspar conteúdo protegido nem presumir que conteúdo público permite treinamento comercial.
- Não armazenar dados sensíveis desnecessários.

## Realidade de hardware e custo

Treinar um gerador de vídeo competitivo do zero é uma tarefa de pesquisa de alto custo computacional. Um PC comum ou celular não treina esse sistema em escala comercial. O plano gratuito não autoriza alugar GPU, usar nuvem paga, assinar serviços ou iniciar cobrança. Até existir hardware local compatível e dataset autorizado, o trabalho pode avançar em código, testes sintéticos, protótipos pequenos e validação de dados, mas não se deve prometer um gerador comercial de alta qualidade.

## Decisões que ficam bloqueadas

- Não baixar pesos de terceiros nem integrar modelos externos como solução final.
- Não habilitar a flag de IA no frontend enquanto não houver pesos próprios e inferência real validada.
- Não confundir compositor Canvas/FFmpeg com geração neural.
- Não dizer que o modelo está treinado, que cria pessoas realistas ou que gera MP4 até haver evidência de execução e teste.
- Não comprar hardware nem contratar infraestrutura sem nova autorização explícita.

## Próximo incremento de código

Implementar primeiro o autoencoder espacial pequeno e seus testes unitários opcionais, sem tornar PyTorch obrigatório para o worker atual. Depois executar treinamento real apenas em equipamento local compatível, com dataset autorizado e relatório de recursos.


## Integração conjunta de produto, latentes e rede temporal

- `product_conditioned_video_model.py` liga o encoder de texto, o encoder visual da foto do produto, a fusão de condicionamento e o denoiser 3D em uma única chamada de treinamento/inferência.
- `video_conditioned_denoiser.py` agora aplica atenção temporal própria ao mapa de atributos 3D antes de prever o ruído latente. O formato de entrada permanece `[B,C,T,H,W]`; texto, imagem e timestep precisam estar alinhados por lote.
- `test_product_conditioned_video_model.py` verifica a passagem conjunta, dimensões, valores finitos, gradiente até a imagem e rejeição de lotes desalinhados quando PyTorch está disponível.

**O que esta integração comprova:** a arquitetura e o caminho de gradientes estão conectados em código e podem ser testados com tensores sintéticos. **O que ainda não comprova:** semântica aprendida, fidelidade ao produto, movimento visual convincente, compatibilidade do decoder com os latentes de difusão ou geração MP4 real. Todos os módulos começam com pesos aleatórios. O treinamento continua bloqueado até existir dataset autorizado, hardware local compatível e avaliação reproduzível. A flag de geração permanece desligada.


## Preparação de treino conjunto, compatibilidade e avaliação

- `authorized_video_training_data.py` exige manifesto local íntegro, consentimento explícito por amostra, licença/origem informadas, clipes em cada divisão e `group_id` sem cruzamento entre treino, validação e teste. Imagens de referência do produto também podem constar no manifesto.
- `video_clip_training.py` pode salvar o checkpoint local do autoencoder 3D e um manifesto SHA-256 após treino de reconstrução.
- `video_latent_compatibility.py` executa encode/decode em um clipe real de entrada e verifica canais, forma RGB reconstruída, faixa e MSE.
- `train_product_conditioned_video.py` carrega o checkpoint verificado do autoencoder, congela-o e treina conjuntamente os encoders de texto/imagem, fusão e denoiser temporal. Os lotes locais são `(clipes RGB, token_ids, imagem de referência)`; exige manifesto autorizado e validação separada.
- `video_quality_evaluation.py` mede MAE/PSNR em ROI do produto com máscaras alinhadas e diferenças entre quadros/segunda diferença temporal. São métricas de pixels, não reconhecimento semântico; as máscaras precisam ser anotadas e verificadas, e os resultados exigem inspeção humana.

**Limite de execução:** o código e os gates estão preparados, mas nenhum treino real foi iniciado nesta etapa porque ainda não há dataset de vídeo autorizado fornecido nem checkpoint de autoencoder treinado. Os testes sintéticos validam contratos e fluxo de código; não substituem treinamento nem avaliação comercial. O treinamento permanece local, sem baixar pesos, sem APIs e sem custo contratado.
