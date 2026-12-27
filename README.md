# ROBÔ CRIADOR DE VÍDEOS

Plataforma de criação assistida de vídeos curtos para produtos divulgados por afiliados Shopee.

A interface utiliza a infraestrutura Supabase, os cadastros e planos existentes, o checkout Asaas já configurado e a Edge Function `radar-shopee` para consultar a API de afiliados. A geração e renderização automática de MP4 será conectada em etapa própria, após seleção e validação do provedor.

## Direção técnica da IA de vídeo

O objetivo é desenvolver um motor generativo controlado pelo projeto, sem API comercial externa de geração. O renderizador atual continua sendo o compositor de MP4, mas não deve ser confundido com geração de cenas realistas. Consulte [Motor próprio de geração de vídeos com IA](./AI_VIDEO_ENGINE_PLAN.md) para arquitetura, etapas, requisitos de fidelidade do produto e critérios de aceite.
- [Contrato HTTP do motor de IA](./AI_VIDEO_API_CONTRACT.md): rotas privadas para criar, acompanhar e cancelar gerações.
- `ai-video-client.js`: cliente same-origin preparado para o futuro backend próprio; permanece desativado até o worker GPU estar implantado.
- [Worker de IA (estrutura inicial)](./ai-worker/README.md): validação de pedidos, interface do adaptador de modelo e testes. O worker permanece sem modelo e não gera vídeos até a infraestrutura GPU ser instalada.
- [Persistência da fila de IA](./ai-worker/PERSISTENT_QUEUE.md): desenho da tabela, políticas RLS e fluxo seguro entre app, backend e worker.
- [Migration de trabalhos de vídeo](./supabase/migrations/20261225190000_ai_video_jobs.sql): schema versionado; precisa ser aplicado no Supabase por fluxo autorizado antes de uso.

## Núcleo de geração neural própria — etapas 71–80

Foi implementada uma primeira rota experimental de difusão latente espaço-temporal: encoder visual de referência, denoiser condicionado, objetivo de predição de ruído, sampler, passo de treino, manifesto local de clipes, gates de qualidade e preflight. Veja [documentação e limites](./ai-core/README.md#incremento-de-geração-latente-condicionada--etapas-71-a-80).

**Importante:** o código ainda não equivale a vídeo gerado de verdade em produção. Não há pesos treinados, dataset consentido validado, vetor de condicionamento completo integrado, decoder de clipe ligado ao sampler nem MP4 neural testado. A flag da IA permanece desabilitada. Nenhum serviço pago ou API de geração externa foi adicionado.


## Runtime neural local — etapas 81–90

Adicionados encoder treinável de texto, fusão texto/imagem, decoder de clipes, treino local 3D, carregamento seguro de checkpoints e exportação de quadros/MP4 com FFmpeg local. A rota completa está em [end_to_end_video_runtime.py](./ai-core/end_to_end_video_runtime.py). Ela permanece experimental e bloqueada sem pesos treinados e avaliação real. Não há API externa ou serviço pago.
