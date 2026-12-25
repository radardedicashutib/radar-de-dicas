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
