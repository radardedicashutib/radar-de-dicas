# Motor próprio de geração de vídeos com IA

## Objetivo do produto

Construir um gerador de vídeos comerciais controlado pelo projeto, em que o afiliado informa um link de produto da Shopee e recebe um vídeo vertical pronto para publicar. O sistema não deve depender de uma plataforma SaaS de geração de vídeo nem enviar imagens de produtos para uma API comercial de terceiros.

A meta de longo prazo é desenvolver um modelo próprio. É importante separar isso da primeira infraestrutura funcional: hospedar e operar um modelo de pesos abertos em servidor próprio não significa que o modelo-base foi criado por nós. Treinar um modelo fundacional de vídeo do zero exige grande conjunto de dados licenciado, equipe especializada e infraestrutura de computação de alto desempenho.

## Experiência esperada

1. O afiliado cola o link do produto.
2. O sistema consulta os dados e imagens do produto pela integração Shopee já existente.
3. A IA prepara um roteiro visual e divide o anúncio em cenas.
4. O motor gera cenas com aparência realista, mantendo o produto fiel à imagem de referência.
5. O compositor adiciona narração, trilha, legendas e transições.
6. O usuário visualiza e exporta MP4 vertical 9:16.

Estilos desejados: UGC/demonstração, POV, review, unboxing, viral, anúncio comercial e apresentador. Não inserir nome, marca, logotipo, preço ou desconto sobre o vídeo gerado; usar chamada genérica, salvo configuração futura expressa.

## Estado atual confirmado no repositório

- A aplicação web e o fluxo de consulta de produto Shopee já existem.
- `video-engine.js` usa Canvas e FFmpeg WebAssembly para compor/renderizar MP4 a partir de imagens, textos e áudio.
- O motor atual anima imagens estáticas e cria motion graphics; ele não sintetiza atores, mãos, ambientes ou ações realistas.
- Não existe ainda um serviço de inferência de vídeo generativo conectado.
- Supabase Edge Functions podem cuidar de autenticação, dados e coordenação, mas não devem ser tratadas como infraestrutura GPU para inferência de vídeo.

## Arquitetura-alvo sem API comercial de geração

### Camada A — aplicação e produto
Manter a interface, autenticação, planos, checkout Asaas e consulta Shopee existentes. A interface solicita uma geração e acompanha o estado do trabalho.

### Camada B — orquestrador próprio
Um backend controlado pelo projeto valida o pedido, cria um identificador de trabalho, registra parâmetros e envia o trabalho para uma fila. Estados mínimos: `queued`, `preparing`, `generating`, `compositing`, `completed`, `failed`.

### Camada C — worker de IA em GPU própria/gerenciada pelo projeto
Um serviço de inferência implantado em máquina GPU sob controle do projeto recebe o roteiro, imagem de referência e parâmetros de cena. Deve executar o modelo localmente no servidor, sem chamada a API SaaS externa. A escolha de hardware/modelo depende de benchmark real de VRAM, resolução, duração e tempo por vídeo.

### Camada D — composição e entrega
O compositor existente pode continuar responsável por legendas, trilha, narração, transições, CTA e MP4 final. Os clipes gerados pelo worker entram como material de cena. Os arquivos finais ficam em armazenamento controlado pelo projeto, com URLs temporárias e política de expiração.

## Fidelidade do produto e segurança

- A imagem de referência do produto deve ser preservada e usada como condição visual.
- Não inventar especificações, recursos ou resultados do produto no roteiro.
- Evitar alterações de marca, formato, cor, quantidade de peças e detalhes reconhecíveis.
- Incluir revisão de licença dos pesos, código e dados antes de qualquer implantação.
- Usar somente imagens/dados com direito de uso; não treinar com conteúdo privado ou sem autorização.
- Proteger URLs de origem, credenciais, arquivos e resultados dos usuários.

## Estratégia de propriedade do modelo

1. **Infraestrutura própria:** construir o orquestrador, fila, worker, armazenamento, telemetria e pipeline sob controle do projeto.
2. **Base técnica auto-hospedada (opcional):** caso seja aprovada, executar pesos abertos em GPU própria/gerenciada pelo projeto. Isso evita API de terceiro, mas não torna os pesos um modelo original do projeto.
3. **Especialização própria:** preparar conjunto de dados licenciado e avaliar fine-tuning/LoRA para cenas comerciais, consistência de produto e estilos de afiliado.
4. **Modelo fundacional próprio:** pesquisar treinamento do zero somente após comprovar disponibilidade de dados, orçamento computacional e equipe. Não prometer essa etapa como algo simples ou imediato.

## Fases de implementação

### Fase 1 — contrato técnico e isolamento do motor
- Definir formato de entrada/saída entre app, orquestrador, worker e compositor.
- Criar adaptador de geração com estado explícito e erro claro quando o worker ainda não estiver configurado.
- Não simular geração real com animação Canvas.

### Fase 2 — infraestrutura de execução
- Escolher ambiente GPU sob controle do projeto.
- Implantar worker privado, fila, armazenamento e autenticação serviço-a-serviço.
- Medir custo operacional, VRAM, latência e taxa de falhas.

### Fase 3 — geração de cenas
- Implementar geração por cena com imagem de referência.
- Avaliar consistência do produto, anatomia, movimento, qualidade e duração.
- Permitir regenerar apenas uma cena com os mesmos dados do produto.

### Fase 4 — acabamento comercial
- Integrar clipes reais ao compositor MP4 existente.
- Adicionar narração, legendas, trilha e CTA.
- Validar reprodução em Android e exportação vertical 9:16.

### Fase 5 — especialização e modelo próprio
- Coletar exemplos autorizados e curados.
- Medir se fine-tuning resolve os principais erros.
- Planejar treinamento original somente com viabilidade técnica e financeira demonstrada.

## Critérios de aceite

- Nenhuma chamada para API comercial externa de geração de vídeo.
- O app não informa que gerou vídeo real quando só houve composição de imagem.
- O estado de cada trabalho é consultável e erros são apresentados de forma compreensível.
- O produto de referência continua visualmente fiel.
- O MP4 final é vertical 9:16 e reproduz corretamente em Android.
- Login, planos, pagamento e consulta Shopee existentes permanecem preservados.

## Fora do escopo desta etapa

Este documento não instala modelo, não cria capacidade GPU, não treina pesos e não afirma que a geração realista já está funcionando. É a especificação técnica para implementar essas partes sem mascarar as limitações do motor atual.

## Requisitos adicionais: operação mobile-first e execução remota

O usuário final deve conseguir operar o fluxo completo em um smartphone Android moderno, sem precisar manter o computador pessoal ligado. O celular é o painel de controle; a inferência generativa deve acontecer em um worker remoto com GPU, privado e autenticado.

### Jornada obrigatória no celular
1. Colar o link do produto ou escolher um produto já identificado.
2. Conferir nome e imagem de referência; corrigir apenas se necessário.
3. Escolher um estilo simples (Viral, UGC, POV, Review, Unboxing ou Ads) e iniciar a geração.
4. Acompanhar o trabalho com estados claros: na fila, preparando, gerando cenas, finalizando vídeo, pronto ou falhou.
5. Poder sair da página e voltar depois para consultar o mesmo trabalho, sem perder o identificador.
6. Reproduzir o MP4 com controles nativos do Android e baixar/compartilhar o arquivo final.

### Requisitos técnicos mobile
- Não executar inferência de vídeo no navegador nem exigir GPU no telefone.
- Manter chamadas e respostas pequenas; transferir mídia por URLs assinadas de curta duração.
- Exibir progresso real vindo do backend; nunca inventar percentual ou concluir antes do upload e validação do MP4.
- Tratar perda de rede, retomada da página, expiração de URL e repetição de consulta sem criar trabalhos duplicados.
- Usar botões grandes, campos mínimos, layout responsivo e mensagens de erro em português claro.
- Validar no Android real: autenticação, envio do pedido, retomada após fechar/reabrir o navegador, reprodução, download e compartilhamento.

### Condição para habilitar a geração generativa
A interface de geração remota só pode ser habilitada depois que o endpoint de jobs estiver implantado, as migrações necessárias estiverem aplicadas, o worker GPU estiver conectado e uma inferência real tiver produzido um MP4 vertical validado por FFprobe. Até lá, a flag `ROBO_AI_VIDEO_CONFIG.enabled` permanece `false`; o renderizador local existente deve ser identificado honestamente como composição de imagens, não como geração de cenas realistas.

### Limite de infraestrutura
Não provisionar GPU, contratar serviços, baixar checkpoints grandes ou gerar custos sem autorização expressa. Antes da escolha do worker, registrar GPU/VRAM disponíveis, licença do modelo, custo estimado, tempo por vídeo e política de armazenamento.
