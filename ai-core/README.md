# Núcleo próprio de IA — ROBÔ CRIADOR DE VÍDEOS VIRAIS

## Objetivo
Construir gradualmente modelos, dados, ferramentas e runtime sob controle do projeto. Não usar APIs de geração, inferência hospedada ou serviços externos como dependência do produto.

## Princípios
- Código do projeto e formatos de dados versionados neste repositório.
- Execução local ou em infraestrutura controlada pelo projeto.
- Nenhum envio de imagens, vídeos ou dados de clientes para treinamento sem consentimento e base legal.
- Separar dados de treino, validação e teste por origem/sessão para reduzir vazamento.
- Registrar licença, proveniência, consentimento e hashes dos arquivos.
- Não habilitar geração real até existir um modelo treinado/validado e benchmark reproduzível.
- Não chamar composição procedural de IA generativa.

## Ferramentas implementadas
1. `dataset_manifest.py`: valida estrutura do manifesto, caminhos, hashes e metadados obrigatórios.
2. `dataset_builder.py`: planeja divisões determinísticas de treino, validação e teste por amostra.
3. `dataset_group_split.py`: mantém amostras da mesma sessão/origem no mesmo grupo de divisão para reduzir vazamento.
4. `dataset_audit.py`: detecta duplicidades, vazamento entre divisões e metadados de consentimento/origem/licença ausentes.
5. `media_probe.py`: identifica assinaturas básicas JPEG, PNG, WebP, MP4 e WebM e compara com o tipo declarado.
6. `media_metadata.py`: lê dimensões e proporção de imagens PNG/JPEG sem bibliotecas externas.
7. `mp4_metadata.py`: lê duração e dimensões declaradas de faixa de vídeo em contêiner MP4 sem carregar o vídeo inteiro.
8. `dataset_report.py`: gera resumo JSON com contagens, formatos identificados, metadados MP4 disponíveis e bloqueios de elegibilidade.
9. `temporal_sequence.py`: valida sequências de quadros, índices, timestamps crescentes e dimensões consistentes.
10. `temporal_clip_builder.py`: monta janelas temporais ordenadas de quadros para preparar exemplos de clipes de movimento.
11. `motion_descriptor.py`: calcula deslocamento, velocidade e aceleração aproximada a partir de coordenadas 2D fornecidas para cada track; não detecta pontos no vídeo nem reconhece ações.\n12. `motion_feature_encoder.py`: transforma janelas de coordenadas já anotadas em vetores numéricos de tamanho fixo, com normalização configurável e rótulo consistente por janela; é uma preparação de atributos, não um classificador treinado.\n13. `motion_dataset.py`: valida exemplos vetoriais rotulados, dimensões consistentes, valores finitos e duplicidades antes do treino.\n14. `motion_baseline.py`: implementa um classificador experimental de centróides mais próximos, determinístico e sem dependências externas.\n15. `motion_metrics.py`: calcula acurácia, precisão, recall, F1 por classe e matriz de confusão.\n16. `motion_model_io.py`: salva e carrega artefatos JSON versionados do classificador experimental.\n17. `motion_experiment.py`: executa treino, validação e teste separado, bloqueando vazamento de `group_id` entre divisões.\n18. `motion_model_card.py`: registra uso pretendido, limitações e métricas do baseline.

O planejador por grupo exige um campo de agrupamento explícito, como `group_id`, que deve representar uma sessão de captura ou origem comum. Ele não deduz relações entre amostras nem substitui auditoria de similaridade visual.

O validador temporal exige `sequence_id`, `frame_index`, `timestamp_seconds`, `width` e `height` por quadro. Identifica índices repetidos, lacunas, timestamps fora de ordem e mudanças de dimensão.\n\nO construtor de clipes recebe quadros com `id`, `sequence_id`, `frame_index` e `timestamp_seconds` e cria janelas de tamanho e avanço configuráveis. Descarta janelas com lacunas ou saltos de tempo excessivos. Ele organiza metadados; não calcula fluxo óptico, não reconhece ações e não cria dados visuais.

O descritor de movimento recebe observações 2D já anotadas/rastreadas (`sequence_id`, `track_id`, `frame_index`, `timestamp_seconds`, `x`, `y` e `confidence` opcional). Calcula deslocamento, componentes de velocidade, rapidez média/máxima e uma aceleração aproximada por track. As coordenadas precisam usar a mesma escala dentro de cada track. O módulo não extrai coordenadas de imagens, não executa visão computacional e não infere significado de ações.\n\nO codificador de atributos cria janelas com quantidade fixa de quadros, exige rótulo único por janela e produz vetores com coordenadas normalizadas e diferenças temporais. Janelas com lacunas, timestamps inválidos ou rótulos misturados são descartadas. Os rótulos precisam vir de anotação externa confiável; o codificador não reconhece ações.\n\nA validação de exemplos verifica vetores numéricos de tamanho uniforme e rótulos antes do treino. O baseline de centróides aprende a média de cada classe e prevê pela menor distância euclidiana quadrática; é apenas um primeiro classificador clássico para comparar experimentos, não uma rede neural nem um gerador de vídeo. As métricas devem ser calculadas em dados de teste separados por origem/sessão, nunca nos mesmos exemplos usados no ajuste.\n\nO executor experimental exige divisões train/validation/test e `group_id` exclusivo por divisão; treina apenas com train, reporta validation e mede test retido. Os artefatos JSON do baseline têm versão de esquema e são validados ao carregar. O cartão do modelo documenta o uso restrito e as limitações. Nenhuma dessas ferramentas cria vídeo ou prova desempenho em dados reais.

\n19. `motion_class_balance.py`: mede distribuição de classes e razão de desequilíbrio; não corrige os dados automaticamente.\n20. `motion_prediction.py`: expõe distâncias aos centróides e margem; a pontuação não é probabilidade calibrada.\n21. `motion_predictions_export.py`: exporta previsões em JSONL para auditoria.\n22. `motion_artifact_integrity.py`: gera e verifica envelope SHA-256 de artefato salvo.\n23. `motion_split_report.py`: resume cobertura de classes por divisão e alerta sobre classes ausentes.\n24. `motion_experiment_summary.py`: exporta resumo JSON sem serializar o objeto executável do modelo.\n\n\n25. `motion_confidence_gate.py`: permite abstenção quando a distância ultrapassa limite definido; não trata distância como probabilidade.\n26. `motion_batch_predict.py`: executa previsões em lote, preserva ordem e reporta erros por linha.\n27. `motion_normalized_metrics.py`: calcula matriz de confusão normalizada por classe real.\n28. `motion_group_metrics.py`: avalia resultados por grupo de captura e destaca o pior grupo.\n29. `motion_label_schema.py`: cria e valida vocabulário ordenado de rótulos e índices.\n30. `motion_validation_threshold.py`: seleciona limite de distância usando apenas amostras de validação para cobertura desejada.\n\n## Limites das verificações
A leitura de dimensões não decodifica integralmente as imagens. A checagem de assinatura não garante que um vídeo ou imagem esteja íntegro. O relatório não comprova direitos autorais, consentimento legal, qualidade visual, fidelidade de produto ou adequação ao treinamento. O leitor de imagem cobre PNG/JPEG. O leitor MP4 extrai duração do filme e dimensões da faixa marcada como vídeo, sem decodificar quadros; arquivos MP4 incompletos ou com estrutura não reconhecida podem não produzir metadados.

## Etapas de desenvolvimento
1. Contratos de dados e manifesto verificável.
2. Curadoria, validação, auditoria cruzada e inspeção técnica de mídia.
3. Baselines próprios e testes de qualidade/reprodutibilidade.
4. Pesquisa de arquitetura e treinamento de modelos pequenos em hardware disponível.
5. Avaliação de fidelidade de produto, movimento, anatomia e consistência temporal.
6. Runtime próprio e integração ao estúdio, somente após benchmarks.
7. Escala gradual conforme capacidade computacional gratuita disponível.

## Limites atuais do projeto
Este núcleo ainda não contém um modelo generativo treinado. Um manifesto ou relatório aprovado comprova apenas verificações técnicas e metadados, não capacidade de gerar vídeo. Não há dependência de Wan2.2 neste núcleo novo; o adaptador legado permanece isolado até substituição validada.

## Formato do manifesto
JSON UTF-8 com `schema_version`, `dataset_id` e `samples`. Cada amostra contém `id`, `split`, `media_path`, `sha256`, `media_type`, `source`, `license`, `consent` e `tags`. Divisões permitidas: `train`, `validation`, `test`. Tipos: `image` e `video`. Os caminhos devem ser relativos, sem traversal, URLs ou caminhos absolutos.


## Arquitetura neural própria de vídeo

A decisão técnica e o roteiro de implementação estão em [`VIDEO_MODEL_ARCHITECTURE.md`](VIDEO_MODEL_ARCHITECTURE.md). A proposta é um modelo de difusão latente espaço-temporal condicionado por imagem de produto e texto, treinado do zero pelo projeto. **É uma especificação, não código de modelo treinável**: ainda não há autoencoder neural, rede temporal, pesos próprios nem geração real implementados. O próximo incremento é o protótipo espacial pequeno, com PyTorch opcional, antes de avançar para movimento e difusão.


## Primeiro protótipo neural espacial

- `neural_frame_autoencoder.py`: implementa uma arquitetura convolucional própria de encoder/decoder RGB com redução e reconstrução espacial em fator 8, inicialização aleatória e perda MSE. PyTorch é opcional e não é instalado pelo worker.
- `test_neural_frame_autoencoder.py`: verifica o comportamento sem PyTorch e, quando a dependência estiver instalada, testa dimensões, faixa de pixels, perda e rejeição de entradas inválidas.

**Limite importante:** este é um autoencoder de quadros individuais. Ele ainda não aprende movimento, não condiciona por texto ou imagem de produto e não gera vídeo. Não há treinamento executado nem pesos produzidos. É a primeira peça neural do plano, não o gerador final. O próximo passo é implementar um ciclo de treinamento local reproduzível, com dataset de imagens autorizado e checkpoint verificável.


## Treinamento local do protótipo espacial

- `train_frame_autoencoder.py`: ciclo de treino local com AdamW, seed, validação separada, MSE e salvamento de `state_dict` sem baixar pesos ou dados.
- O manifesto local registra configuração, métricas por época e SHA-256 do checkpoint; `video_generation_ready` permanece explicitamente falso.
- O treino recebe lotes de tensores RGB normalizados fornecidos pelo operador. A origem/licença/consentimento e a separação por sessão precisam ser garantidos pelo dataset antes da chamada.

O loop foi implementado, mas **não foi executado para treinar pesos neste repositório**: não há dataset aprovado nem ambiente PyTorch/GPU confirmado. Os testes de treino são condicionais à disponibilidade local de PyTorch; no ambiente padrão, validam que a dependência ausente é reportada sem quebrar os testes gerais.


## Primeiro protótipo neural espaço-temporal

- `neural_clip_autoencoder.py`: adiciona encoder/decoder convolucional 3D que recebe clipes RGB em formato `[B, 3, T, H, W]`, reduz resolução espacial e preserva o comprimento temporal na reconstrução.
- `test_neural_clip_autoencoder.py`: verifica a dependência opcional e, quando PyTorch está disponível, testa formato, faixa de pixels e rejeição de clipes inválidos.

Esse protótipo aprende reconstrução de clipes, não geração a partir de ruído. Ainda não tem atenção temporal, condicionamento de texto/produto, sampler de difusão ou treinamento executado. O autoencoder de quadros e o de clipes são protótipos separados de pesquisa; nenhum deve ser anunciado como gerador pronto.


## Dez etapas do núcleo de difusão

1. `diffusion_schedule.py`: cronograma linear de beta e mistura de ruído para vetores.
2. `timestep_embedding.py`: embedding sinusoidal de timestep.
3. `conditioning_contract.py`: contrato validado para prompt, hash da referência e guidance.
4. `temporal_attention.py`: atenção temporal opcional sobre tensores latentes 3D.
5. `residual_block_3d.py`: bloco residual convolucional 3D.
6. `latent_denoiser.py`: protótipo de preditor de ruído em latentes de vídeo.
7. `diffusion_sampler.py`: ciclo determinístico simplificado de amostragem latente.
8. `diffusion_training_step.py`: perda MSE de predição de ruído para treino local.
9. `model_checkpoint_io.py`: manifesto local e verificação SHA-256 de checkpoint.
10. `generation_contract.py`: contrato de formato vertical, quadros, FPS, seed e referência.

Cada etapa possui teste próprio. Esses componentes formam uma base experimental, não uma pipeline de vídeo comercial validada. O sampler atual é uma implementação didática mínima e os módulos de rede dependem de PyTorch opcional. Ainda não há texto codificado em embeddings semânticos, encoder de referência conectado ao denoiser, treino real, pesos treinados ou MP4 gerado. A validação de 9:16 exige proporção vertical correta (largura × 16 = altura × 9).


## Incremento de condicionamento e preparação de clipes (10 componentes)

31. `prompt_tokenizer.py`: tokenização determinística de texto, incluindo pontuação e caracteres portugueses; não compreende semântica.
32. `text_vocabulary.py`: cria e valida vocabulário versionado com frequência mínima e limite de tokens.
33. `text_encoding.py`: converte tokens em IDs com BOS, UNK e padding; ainda não produz embeddings aprendidos.
34. `image_condition_contract.py`: valida metadados RGB e hash da imagem de referência; não codifica pixels.
35. `conditioning_batch.py`: valida alinhamento entre prompts e hashes de referência em lotes.
36. `video_clip_contract.py`: valida duração em quadros, dimensões, FPS e proporção vertical/horizontal.
37. `clip_normalization.py`: normaliza valores RGB finitos para [0,1] sem alterar a entrada.
38. `temporal_sampling.py`: seleciona índices de quadros uniformemente e de forma determinística.
39. `conditioning_fusion.py`: combina vetores de texto/imagem já calculados e retorna diferença; não cria os vetores.
40. `generation_seed.py`: valida semente inteira para experimentos reproduzíveis.

Cada componente tem teste unitário próprio. Esses módulos organizam entradas e dados para futuros encoders aprendidos; não representam um encoder de texto ou imagem treinado, não geram embeddings semânticos e não habilitam geração de vídeo. A geração real continua desabilitada até haver treinamento e avaliação reproduzíveis.


## Incremento de treinamento e condicionamento (10 componentes)

41. `latent_scaling.py`: aplica e desfaz escala explícita de latentes com validação de valores finitos.
42. `classifier_free_guidance.py`: combina previsões condicionais e incondicionais de ruído segundo a escala CFG.
43. `temporal_valid_mask.py`: cria máscaras para sequências temporais com padding.
44. `attention_mask.py`: cria máscara booleana para tokens de padding.
45. `embedding_table.py`: tabela de embeddings de tokens inicializada do zero, treinável quando PyTorch estiver instalado.
46. `sinusoidal_position_encoding.py`: gera codificação posicional senoidal para sequências.
47. `sequence_pooling.py`: calcula média mascarada de vetores de tokens.
48. `conditioning_dropout.py`: decisão determinística de descarte de condicionamento a partir de valor aleatório fornecido.
49. `training_batch_contract.py`: valida alinhamento de clipes, IDs de tokens e hashes de referência.
50. `ema_update.py`: atualização numérica de média móvel exponencial para parâmetros.

Cada componente tem teste unitário. O embedding é apenas uma tabela inicializada aleatoriamente; não existe ainda encoder semântico treinado. As rotinas CFG e EMA são operações matemáticas auxiliares, não comprovam qualidade de vídeo. O treinamento real continua dependendo de dados licenciados/consentidos, PyTorch e capacidade computacional local adequada.


## Incremento de arquitetura e treinamento (10 componentes)

51. `conditioning_projector.py`: projeção neural treinável de vetores de condicionamento já codificados.
52. `cross_attention.py`: bloco opcional de atenção cruzada para sequências de consulta e condicionamento.
53. `latent_statistics.py`: estatísticas numéricas para calibração de latentes.
54. `temporal_pooling.py`: agrupamento médio de atributos de quadros em janelas temporais.
55. `diffusion_loss_weight.py`: valida pesos positivos por timestep para objetivos de difusão.
56. `training_config.py`: contrato de hiperparâmetros de treino reproduzível.
57. `gradient_clip.py`: helper opcional para limitar norma dos gradientes com PyTorch.
58. `diffusion_timestep_batch.py`: valida índices de timestep alinhados ao lote.
59. `inference_config.py`: valida passos, guidance e seed para inferência local.
60. `latent_shape_contract.py`: valida dimensões de latentes espaço-temporais.

Cada módulo tem teste unitário. Os blocos neurais são inicializados do zero e dependem de PyTorch local; não há pesos treinados nem encoder completo. A atenção cruzada ainda precisa ser ligada a encoders efetivamente treinados e validada em clipes reais.


## Incremento de execução de treinamento e pré-verificação (10 componentes)

61. `conditioning_dropout_mask.py`: cria máscara de descarte de condicionamento por amostra.
62. `diffusion_batch_plan.py`: organiza índices em lotes determinísticos.
63. `learning_rate_schedule.py`: agenda taxa de aprendizado com aquecimento e decaimento cosseno.
64. `early_stopping.py`: acompanha melhoria de validação e paciência para parada antecipada.
65. `gradient_accumulation.py`: identifica limites de acumulação de gradientes, incluindo último lote parcial.
66. `validation_monitor.py`: seleciona a melhor época a partir de métricas de validação.
67. `model_parameter_count.py`: calcula contagem de parâmetros a partir de formas declaradas.
68. `model_input_signature.py`: gera assinatura SHA-256 estável para configuração de entrada.
69. `experiment_seed_stream.py`: deriva sementes determinísticas separadas por etapa.
70. `inference_preflight.py`: bloqueia inferência quando checkpoint, validação do modelo ou runtime local não estão prontos.

Cada componente possui teste unitário. O pré-check é deliberadamente conservador: não considera um modelo pronto apenas porque o código existe. Ainda não há checkpoint generativo treinado nem execução de inferência real aprovada.


## Incremento de geração latente condicionada — etapas 71 a 80

71. `reference_image_encoder.py`: encoder convolucional próprio para transformar imagem RGB em vetor visual aprendido; inicialização aleatória, sem pesos treinados.
72. `video_conditioned_denoiser.py`: rede 3D que recebe latente ruidoso e vetor de condicionamento e prevê ruído para cada quadro/posição espacial.
73. `video_diffusion_objective.py`: objetivo real de treinamento epsilon-prediction em latentes 5D, com ruído amostrado e schedule por timestep.
74. `video_diffusion_sampler.py`: amostrador DDIM determinístico simplificado para iterar da amostra ruidosa à estimativa limpa.
75. `video_training_step.py`: passo de otimização com backward, clipping de gradiente e atualização do otimizador.
76. `video_generation_pipeline.py`: orquestra geração latente, bloqueando execução quando o checkpoint não foi verificado.
77. `local_clip_manifest.py`: valida manifestos locais de clipes, caminho seguro, grupo de captura, consentimento e SHA-256.
78. `video_generation_quality.py`: verifica forma, finitude e explosão numérica de latentes antes da decodificação.
79. `video_model_card.py`: registra hash, passos de treino, dataset e avaliação; impede declarar geração real sem evidência.
80. `video_generation_preflight.py`: verifica dependências, checkpoint, decoder e pasta de saída antes da inferência.

Cada etapa tem teste unitário. Este incremento conecta componentes de treinamento e amostragem em uma primeira rota neural de difusão latente, mas **ainda não é um gerador utilizável**: os pesos são aleatórios, não existe checkpoint treinado, o vetor de condicionamento ainda precisa ser produzido por encoders treinados e conectados em um fluxo completo, e o decoder/encoder de clipes precisa ser integrado e avaliado. O sampler e o denoiser são protótipos experimentais. Não houve treino de pesos nem renderização MP4 neste incremento. O projeto continua sem serviço externo ou custo contratado.


## Incremento de runtime neural local — etapas 81 a 90

81. `neural_text_encoder.py`: encoder de texto treinável com embedding e Transformer inicializados do zero.
82. `video_conditioning_encoder.py`: fusão neural dos vetores de texto e imagem em um condicionamento comum.
83. `video_clip_decoder.py`: decodificação de latentes em clipes RGB usando o autoencoder espaço-temporal próprio.
84. `video_clip_training.py`: ciclo local de treino/validação do autoencoder 3D de clipes.
85. `video_checkpoint_loader.py`: carregamento local de state_dict somente após verificação SHA-256 e modo seguro.
86. `video_frame_export.py`: exportação de quadros RGB decodificados em PNG numerado.
87. `local_mp4_encoder.py`: montagem local de MP4 H.264 via FFmpeg instalado no equipamento.
88. `end_to_end_video_runtime.py`: encadeamento experimental de amostragem latente, decoder, quadros e MP4.
89. `video_runtime_preflight.py`: verifica PyTorch, Pillow e FFmpeg locais.
90. `video_generation_smoke_test.py`: exige aprovação de runtime, checkpoint, condicionamento, decoder e MP4 antes de liberar a flag.

Cada etapa tem teste. **A rota de exportação MP4 está codificada, mas ainda não foi executada com pesos treinados.** O autoencoder 3D é um modelo de reconstrução, não um decoder treinado para latentes de difusão; a compatibilidade entre ambos ainda precisa ser aprendida e validada. O encoder de texto e o encoder visual também começam com pesos aleatórios. O denoiser precisa receber embedding de timestep e ser treinado com clipes e condicionamento alinhados. Portanto, o sistema ainda não está pronto para gerar um vídeo neural convincente. O próximo bloqueio real é preparar um dataset local autorizado e executar treino/avaliação em equipamento com PyTorch adequado; não se deve anunciar um teste de geração aprovado até produzir e inspecionar um MP4 real.


## Treinamento local da difusão de vídeo (incremento)

`train_video_diffusion.py` executa treino local do denoiser de difusão latente com lotes previamente preparados `(latent, condition)`, amostragem determinística de timesteps, otimização AdamW, clipping de gradiente e validação. Ele não prepara vídeos brutos, não treina o autoencoder nem os codificadores de imagem/texto, e não declara geração pronta. É necessário fornecer latentes e condicionamentos compatíveis produzidos por componentes próprios já treinados. PyTorch e hardware de treino continuam sendo dependências locais opcionais; nenhum serviço hospedado é usado.


## Integração do condicionamento de produto

`product_conditioning_runtime.py` conecta o encoder de texto treinável, o encoder de imagem de referência e o módulo de fusão em um vetor de condição para o denoiser. A integração é testada quanto a formato e valores finitos. Os encoders começam com pesos aleatórios: sem treino supervisionado/alinhado com dados licenciados, eles não compreendem descrições nem preservam semanticamente o produto. O teste de forma não equivale a validação comercial ou geração pronta.


## Integração conjunta de condicionamento e rede temporal

- `product_conditioned_video_model.py`: encadeia tokens de texto, imagem RGB do produto, fusão de condicionamento e previsão de ruído em latentes 5D.
- `video_conditioned_denoiser.py`: aplica atenção temporal própria aos atributos espaço-temporais antes da previsão de ruído.
- `product_conditioning_runtime.py`: agora registra os encoders e a fusão como submódulos PyTorch, permitindo que o otimizador receba seus parâmetros no treinamento conjunto.
- `test_product_conditioned_video_model.py`: verifica passagem integrada, gradiente da imagem, registro dos parâmetros e rejeição de lotes desalinhados.

A integração é estrutural e experimental. Os pesos continuam aleatórios; ainda não foi executado treinamento real, não há validação semântica da descrição nem da fidelidade do produto e o decoder atual ainda precisa ser compatibilizado com latentes de difusão treinados. Nenhuma flag de geração foi ativada.


## Treinamento conjunto e avaliação real (preparação)

- `authorized_video_training_data.py`: bloqueia treino sem consentimento explícito, licença/origem, clipes em train/validation/test e grupos de captura sem vazamento entre divisões.
- `video_clip_training.py`: treina reconstrução espaço-temporal e, opcionalmente, salva checkpoint local com manifesto SHA-256.
- `video_latent_compatibility.py`: verifica encode/decode do autoencoder em clipe de entrada real e confirma canais, dimensões e faixa RGB.
- `train_product_conditioned_video.py`: carrega checkpoint verificado do autoencoder, congela o decoder/encoder e treina em conjunto os encoders de texto/imagem, fusão e denoiser temporal.
- `video_quality_evaluation.py`: calcula fidelidade pixelar de ROI do produto (MAE/PSNR com máscara alinhada) e continuidade temporal (diferença entre quadros e aceleração aproximada).

O treino conjunto recebe lotes preparados localmente como `(clipes RGB, token_ids, imagem de referência)`. As máscaras de avaliação do produto precisam ser anotadas/alinhadas; os indicadores são proxies de pixels e não medem identidade semântica nem qualidade perceptual. A execução real permanece pendente de dataset autorizado e hardware local compatível. Não houve treinamento nesta etapa, não há pesos treinados e a flag de geração continua desligada.


## Diagnóstico do computador local (sem instalação)

Execute no próprio computador que será usado para treinamento:

```bash
python ai-worker/doctor.py
```

O relatório JSON informa versão do Python, quantidade de CPUs, RAM total/disponível quando o sistema operacional expõe esses dados, espaço total/livre no disco da pasta atual, FFmpeg/FFprobe, GPUs NVIDIA detectadas e estado do PyTorch/CUDA. O diagnóstico é somente de leitura: não instala pacotes, não baixa pesos, não envia vídeos e não inicia treinamento.

A ausência de NVIDIA/CUDA não impede testes pequenos em CPU, mas pode tornar treinamento de vídeo impraticável. O relatório não mede velocidade real nem confirma memória suficiente para um modelo; isso exige um benchmark local com resolução, duração e lote definidos. Envie o JSON gerado para avaliar a capacidade real da máquina. Não compartilhe caminhos privados ou outros dados que não queira divulgar.

O comando não pode consultar o computador do usuário remotamente: precisa ser executado na máquina de treinamento. O projeto continua sem habilitar geração real até a validação com dados autorizados, checkpoint verificado e teste de MP4.


## Relatório observado — Samsung Galaxy A54 5G (Pydroid 3)

Em teste manual realizado no Pydroid 3, o aparelho reportou:

- Modelo Android: `SM-A546E`; SoC/hardware: `s5e8835`; plataforma: `erd8835`.
- GPU/EGL informada pelo Android: `mali`; família gráfica identificada como ARM Mali-G68; OpenGL ES reportado: 3.2.
- CPU: 8 processadores lógicos reportados por `os.cpu_count()`.
- `/proc/meminfo`: MemTotal 7.616.012 kB e MemAvailable 2.596.052 kB no instante da medição (valores variam conforme uso do aparelho).
- Armazenamento compartilhado: 105,81 GB total e 2,57 GB livres no instante do teste.
- Um loop Python de um milhão de iterações terminou em aproximadamente 0,4 s no teste pontual. Esse número não é benchmark comparável entre aparelhos nem mede treinamento neural.
- No ambiente Pydroid consultado, PyTorch, NumPy, OpenCV (cv2), Pillow (PIL), FFmpeg e FFprobe não foram encontrados.

### Decisão de capacidade

O aparelho está validado para executar Python básico e testes leves de lógica/preparação. O teste não demonstra suporte a CUDA: a GPU Mali não é uma GPU NVIDIA CUDA, e a consulta não verificou backend alternativo de aceleração para PyTorch. Também não demonstra capacidade para treinar o gerador de vídeo.

**Não instalar dependências grandes nem iniciar treinamento neste celular nesta etapa**, especialmente com apenas cerca de 2,57 GB livres no armazenamento observado. O A54 pode continuar sendo usado para desenvolvimento leve e inspeção de dados. A validação de treinamento deve ocorrer em um computador local que tenha espaço, memória e acelerador compatíveis, após executar `python ai-worker/doctor.py` nessa própria máquina e medir um benchmark real com clipes autorizados.

Esses valores são uma fotografia do ambiente no momento do teste, não especificações permanentes nem prova de que todos os recursos do aparelho estejam disponíveis ao processo Python. A geração real permanece desabilitada.


## Estimativa preliminar de memória para treino de clipes

- `video_training_memory_estimator.py` calcula o tamanho aproximado de um lote RGB e do tensor latente, além de uma estimativa de pico configurável para planejamento.
- O cálculo é determinístico e não aloca tensores, não consulta RAM/VRAM e não executa PyTorch.
- O multiplicador de pico é uma hipótese de planejamento; atenção, gradientes, otimizador, decoder, buffers, fragmentação e implementação real podem alterar muito o consumo.
- O resultado **não é critério de aprovação de hardware**. Antes de treinar, medir consumo real em um benchmark pequeno, no dispositivo-alvo, com o modelo e a configuração exatos.


## Pré-verificação conservadora de memória local

- `local_training_memory_preflight.py` combina a estimativa de tensor com a memória disponível informada pelo operador e uma reserva explícita para o sistema.
- O relatório bloqueia configurações cuja estimativa exceda a memória utilizável.
- Mesmo quando a estimativa cabe, `ready_to_train` permanece `false`: é obrigatório medir o pico real no hardware-alvo e passar pelos demais gates de dataset, pesos, compatibilidade e qualidade.
- Não confundir memória RAM do Android com VRAM dedicada de uma GPU nem usar a estimativa como prova de compatibilidade CUDA.


## Planejador determinístico de clipes

- `video_clip_sampling.py` cria planos reproduzíveis de índices de quadros para clipes de duração e FPS-alvo configuráveis.
- Valida metadados de origem, FPS, duração, stride e rejeita fontes curtas demais ou amostragem com índices duplicados.
- O módulo apenas planeja índices: não decodifica mídia, não redimensiona, não cria tensores e não treina.
- O plano pode ser usado por um futuro extrator local, desde que este confirme FPS/duração reais via FFprobe e valide cada quadro extraído.


## Contratos de pré-processamento de vídeo
- `video_clip_sampling.py` calcula índices temporais determinísticos, sem decodificar mídia.
- `video_tensor_contract.py` valida metadados de layout RGB `[B,C,T,H,W]` e limites observados de pixels normalizados; não inspeciona nem transforma tensores.
- `video_preprocess_record.py` cria registro JSON auditável e hash SHA-256 para uma operação planejada; não extrai quadros nem grava vídeo.
- Os testes verificam contratos e registros sintéticos. Ainda é necessário integrar um decodificador local, usar dados autorizados reais e validar a saída em equipamento compatível antes de qualquer treino.


## Extração local de quadros
- `local_video_frame_extractor.py` chama apenas um executável FFmpeg instalado localmente, com uma lista explícita e ordenada de índices de quadro.
- A rotina não baixa FFmpeg, não envia mídia e não presume consentimento ou licença; verifica se os arquivos de saída esperados existem e não estão vazios.
- `test_local_video_frame_extractor.py` usa subprocesso simulado. Isso valida montagem do comando e tratamento de erros, mas não substitui um teste com FFmpeg real e um vídeo autorizado.


## Validação e organização dos quadros extraídos
- `extracted_frame_validator.py` verifica quantidade, integridade básica de arquivo, metadados de imagem e dimensões consistentes dos quadros extraídos. A leitura de metadados não substitui decodificação visual completa.
- `video_training_batch_manifest.py` agrupa registros de quadros em lotes determinísticos e gera hash do manifesto. Exige hashes SHA-256 por quadro calculados pelo chamador; não lê nem cria os arquivos.
- Os testes usam PNGs mínimos sintéticos e hashes de teste. Nenhum dado real foi criado, enviado ou usado em treinamento.


## Hash real dos quadros e construção de registros

- `frame_file_hash.py` calcula SHA-256 de cada arquivo local em blocos, sem carregar o arquivo inteiro na memória; retorna também o tamanho em bytes.
- `frame_dataset_builder.py` combina a validação de quantidade/metadados/dimensões com o cálculo do hash real de cada arquivo e cria registros ordenados prontos para alimentar o manifesto de lotes.
- Os testes verificam o hash contra a biblioteca padrão e usam arquivos PNG mínimos sintéticos. A validação de metadados continua sem decodificação integral; um arquivo com cabeçalho PNG sintético não comprova que uma imagem real decodifica corretamente.
- Este incremento não executa FFmpeg real, não usa dataset do usuário e não inicia treinamento.


## Manifesto local verificável de lotes

- video_training_batch_manifest.py agora verifica o SHA-256 canônico do manifesto e a continuidade dos índices depois da criação.
- frame_manifest_pipeline.py encadeia validação de metadados, hash real de cada arquivo local, organização em lotes e verificação final do manifesto.
- Os testes usam PNGs sintéticos para verificar o fluxo de arquivos e a detecção de alteração no manifesto. Isso não equivale a decodificação completa de imagem nem a teste com vídeo real.
