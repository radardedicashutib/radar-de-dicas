# Implantação controlada do motor de vídeos

Este checklist separa código versionado de serviços realmente implantados. Um commit no GitHub não aplica migrations, publica Edge Functions, instala pesos nem inicia um worker.

## 1. Banco e armazenamento

Aplicar as migrations na ordem cronológica, somente após revisar o projeto Supabase de destino:

1. `20261225190000_ai_video_jobs.sql`
2. `20261225193000_ai_video_outbox.sql`
3. `20261225200000_ai_video_outbox_claim.sql`
4. `20261225203000_ai_video_outbox_lifecycle.sql`
5. `20261225210000_ai_video_private_storage.sql`
6. `20261225213000_ai_video_jobs_enqueue_outbox.sql`

Depois, confirmar:
- tabela `public.ai_video_jobs` criada com RLS;
- tabela `public.ai_video_job_outbox` sem acesso dos papéis anon/authenticated;
- bucket privado `ai-video-results`;
- RPCs de claim, acknowledge e retry acessíveis somente ao worker confiável;
- trigger `ai_video_jobs_enqueue_outbox` ativo.

Não executar essas migrations automaticamente a partir do deploy do frontend.

## 2. API autenticada

A Edge Function versionada está em `supabase/functions/ai-video-jobs/index.ts`.

Antes de publicar:
- confirmar os secrets `SUPABASE_URL`, `SUPABASE_ANON_KEY` e `SUPABASE_SERVICE_ROLE_KEY` no ambiente Supabase;
- manter verificação JWT ativada no gateway;
- validar login, plano pago, teste grátis, usuário sem acesso e isolamento entre duas contas;
- testar criação, consulta, cancelamento e URL assinada expirada;
- confirmar que a função grava o payload interno em snake_case, compatível com `ai-worker/scene_generator.py`;\n- testar no navegador, com sessão real, criação/consulta/cancelamento pela Edge Function e verificar que a flag `ROBO_AI_VIDEO_CONFIG.enabled` continua desligada até o worker passar no aceite.

O service-role key nunca pode ser incluído no frontend ou no repositório.

## 3. Worker privado

O worker deve rodar em máquina/serviço privado com:
- Python 3 e dependências fixadas;
- FFmpeg e FFprobe instalados;
- `SUPABASE_URL` e `SUPABASE_SERVICE_ROLE_KEY` injetados como secrets;
- backend de inferência local compatível com o adaptador;
- checkpoint completo e manifesto de hashes;
- licença dos pesos revisada para uso comercial;
- GPU/CUDA validada pelo preflight e benchmark.

Iniciar o runner somente depois de confirmar que o backend local está pronto. Não expor porta de inferência à internet.

## 4. Validação obrigatória antes de ativar o estúdio

1. Executar `python -m unittest -v` dentro de `ai-worker`.
2. Executar preflight com o manifesto real e todos os shards do checkpoint.
3. Executar benchmark real de inferência; registrar VRAM, tempo por cena, resolução, duração e hashes.
4. Criar um trabalho de teste com uma conta autorizada.
5. Confirmar que o trigger cria exatamente um evento de outbox.
6. Confirmar claim, geração, composição, validação FFprobe, upload privado e acknowledge.
7. Consultar o trabalho como dono e como outra conta; a segunda conta deve receber 404.
8. Baixar o MP4 pela URL assinada e conferir vídeo vertical e fidelidade do produto.
9. Testar falha/retry, dead-letter, cancelamento, timeout e reinício do worker.

## Estado atual

A API e os adaptadores estão versionados, mas as migrations não estão confirmadas como aplicadas no Supabase ativo, a Edge Function não está confirmada como publicada, e nenhum worker com checkpoint de geração real foi validado. Portanto, mantenha `window.ROBO_AI_VIDEO_CONFIG.enabled` desativado e não anuncie geração generativa operacional até concluir os testes acima.
