# Persistência de trabalhos de vídeo com Supabase

## Migration

`migrations/20261225190000_ai_video_jobs.sql` define a tabela `public.ai_video_jobs`.

Ela registra usuário, estado, progresso, formato 9:16, estilo, quantidade de cenas, entrada JSON, caminho privado do resultado e timestamps.

## Segurança

- RLS habilitada.
- Usuário autenticado só pode ler os próprios trabalhos.
- Usuário autenticado só pode inserir trabalho próprio no estado inicial `queued`, com progresso zero e sem resultado/erro.
- Não há política de UPDATE ou DELETE para usuários.
- Somente o backend confiável/worker com service role deve avançar estados e gravar resultados. A chave service role nunca pode ir para o navegador.
- O arquivo SQL precisa ser aplicado ao projeto Supabase por um fluxo de migration autorizado. Um commit no GitHub não altera o banco ativo.

## Próxima integração

O backend deverá:
1. Validar sessão Supabase e plano/limites antes de inserir.
2. Inserir o trabalho como `queued`.
3. Enfileirar o ID de forma durável; tratar falha entre insert e enqueue com padrão outbox/reconciliador.
4. Atualizar estados por transições permitidas e idempotentes.
5. Guardar MP4 em bucket privado e entregar URL assinada de curta duração.
6. Verificar sempre `user_id` antes de retornar status ou link.

## Estado

A migration e esta especificação são arquivos no repositório. Não foram aplicadas ao Supabase ativo e ainda não existe worker GPU operacional.

## Outbox transacional e idempotência

A migration seguinte, `20261225193000_ai_video_outbox.sql`, acrescenta:

- `idempotency_key` opcional em `ai_video_jobs`, com unicidade por usuário para evitar submissões duplicadas quando o cliente repete uma requisição.
- `ai_video_job_outbox`, uma tabela interna sem acesso de navegador, com um evento `generate_video` por trabalho.
- Agendamento de tentativas, contador de tentativas, lease de processamento, erro mais recente e estado de dead-letter.

### Fluxo esperado do backend/worker

1. Validar a sessão e os limites do plano.
2. Na mesma transação, criar o job e o evento correspondente no outbox.
3. Worker reivindica eventos disponíveis usando bloqueio transacional `FOR UPDATE SKIP LOCKED`, grava `locked_at` e `locked_by` e confirma a transação antes de chamar o modelo GPU.
4. Worker processa com idempotência. Em falha, agenda nova tentativa com backoff em `available_at`; após o limite configurado, move para dead-letter.
5. Um reconciliador pode recuperar leases expirados e detectar jobs sem evento correspondente.

A migration define a estrutura, mas ainda não implementa o endpoint, o worker de reivindicação, as tentativas automáticas ou o reconciliador. Esses componentes precisam ser implementados e testados antes de chamar a fila de operacional. A migration também ainda precisa ser aplicada ao Supabase ativo.

## Reivindicação atômica dos eventos

A migration `20261225200000_ai_video_outbox_claim.sql` adiciona a função `public.claim_ai_video_outbox`. Ela:
- aceita somente chamadas com JWT de role `service_role`;
- valida identificador do worker, lote (1–20) e lease (30–3600 segundos);
- seleciona eventos disponíveis e sem processamento/dead-letter;
- usa `FOR UPDATE SKIP LOCKED` para evitar que dois workers reivindiquem o mesmo evento;
- recupera leases expirados e incrementa o contador de tentativas.

A função somente concede o lease. Ela não chama o modelo, não altera o estado do job e não marca eventos como concluídos. O worker ainda precisa implementar confirmação de sucesso, reagendamento com backoff, dead-letter, cancelamento e reconciliação. A função e as migrations continuam pendentes de aplicação no Supabase ativo.

## Confirmação, retry e dead-letter

A migration `20261225203000_ai_video_outbox_lifecycle.sql` acrescenta:
- `ack_ai_video_outbox`: confirma um evento somente se o worker informado ainda possuir o lease.
- `retry_ai_video_outbox`: libera o lease e agenda nova tentativa após o intervalo configurado.
- Ao atingir o limite de tentativas, marca o evento como dead-letter e o job como `failed`, com mensagem segura para o usuário.

A confirmação do evento não significa que o MP4 foi gerado: o worker só deve confirmar depois de persistir o resultado ou concluir uma etapa durável. A transição do job para `completed` deve ocorrer separadamente, após upload validado do MP4 no bucket privado. Essas funções ainda não foram aplicadas nem testadas no banco Supabase ativo.

## Armazenamento privado dos MP4

A migration `20261225210000_ai_video_private_storage.sql` prepara o bucket privado `ai-video-results`:
- aceita somente `video/mp4`;
- limita cada objeto a 200 MiB;
- não cria política de leitura pública nem acesso direto para os papéis de navegador;
- upload é responsabilidade do backend/worker confiável com service role;
- o backend só emite URL assinada de curta duração depois de conferir que o trabalho pertence ao usuário autenticado.

Convenção recomendada de chave: `<user_id>/<job_id>/final.mp4`. O servidor deve gerar a chave, nunca confiar em um caminho arbitrário enviado pelo navegador. Antes de marcar o job como concluído, validar que o objeto existe, pertence ao prefixo esperado, tem MIME `video/mp4` e tamanho dentro do limite.

Esta migration configura apenas o bucket. Ela ainda não foi aplicada ao Supabase ativo, e o upload, a validação do objeto e a emissão de URL assinada ainda precisam ser implementados no backend.

## Validação e entrega segura do resultado

Os arquivos `result_storage.py` e `test_result_storage.py` definem e testam o contrato de entrega:
- chave de objeto criada pelo servidor no formato `<user_uuid>/<job_uuid>/final.mp4`;
- conferência do proprietário autenticado antes de criar link;
- validação do caminho exato, MIME `video/mp4` e tamanho entre 1 byte e 200 MiB;
- URL assinada HTTPS com validade de 10 minutos.

O módulo usa uma interface de armazenamento, sem credenciais nem chamadas reais ao Supabase. O adaptador Supabase e a integração HTTP ainda precisam ser implementados no backend. Os testes usam armazenamento falso e não comprovam upload ou download real.

## Orquestração do processamento de um job

Os arquivos `pipeline.py` e `test_pipeline.py` definem e testam a sequência de processamento:
1. Carregar o job e conferir o estado.
2. Gerar cenas pelo adaptador do modelo.
3. Compor o MP4.
4. Conferir assinatura MP4 e limite de tamanho.
5. Fazer upload no bucket privado e conferir metadados do objeto.
6. Marcar o job concluído e confirmar o evento outbox.

Os adaptadores de banco, modelo, compositor, armazenamento e outbox são interfaces. Nenhum deles foi conectado ao Supabase ou a uma GPU nesta etapa. O teste usa implementações falsas e comprova somente a lógica de orquestração. Em produção, a operação `mark_completed` precisa ser condicional ao estado/lease atual no banco, e o reconciliador deve lidar com perda de lease entre upload e confirmação.
