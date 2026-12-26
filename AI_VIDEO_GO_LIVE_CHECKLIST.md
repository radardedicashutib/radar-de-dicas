# Checklist de entrada em produção — geração real de vídeos

Este checklist evita ativar uma experiência que ainda não foi validada. A interface pode ser operada pelo Android; a inferência ocorre no worker remoto com GPU.

## 1. Preparação segura (sem custo)
- [ ] Confirmar acesso administrativo ao projeto Supabase correto.
- [ ] Revisar as seis migrations de jobs/outbox/storage e confirmar compatibilidade com o schema ativo.
- [ ] Confirmar bucket privado de vídeos e políticas de acesso.
- [ ] Revisar variáveis de ambiente do worker sem colocar segredos no GitHub.
- [ ] Confirmar que a Edge Function ai-video-jobs está pronta para deploy e que CORS aceita somente a origem de produção.
- [ ] Confirmar contrato entre payload da Edge Function, tabela de jobs, outbox e worker.

## 2. Infraestrutura GPU — exige decisão e autorização
- [ ] Identificar GPU e VRAM do computador/servidor disponível.
- [ ] Verificar licença do modelo e dos pesos antes de baixar ou usar comercialmente.
- [ ] Estimar custo, disponibilidade, tempo de geração, armazenamento e tráfego.
- [ ] Escolher execução local ou servidor remoto. Se houver cobrança, obter autorização explícita antes de provisionar.
- [ ] Instalar dependências do runtime e obter pesos apenas de fonte/licença aprovadas.
- [ ] Executar preflight do manifesto, checksums, CUDA, VRAM e suporte a image-to-video portrait.

## 3. Implantação controlada
- [ ] Aplicar migrations no Supabase somente após revisão e autorização.
- [ ] Implantar a Edge Function com segredos no ambiente Supabase, nunca no frontend.
- [ ] Implantar worker privado com autenticação serviço-a-serviço.
- [ ] Validar claim/ack/retry da outbox e idempotência dos jobs.
- [ ] Manter ROBO_AI_VIDEO_CONFIG.enabled=false até passar todos os testes.

## 4. Teste de aceitação real
- [ ] Criar um job autorizado com uma imagem de produto cujo uso seja permitido.
- [ ] Confirmar que o worker executou inferência real, e não apenas animação de imagem.
- [ ] Gerar MP4 vertical e validar assinatura, codec, resolução, duração e tamanho via FFprobe.
- [ ] Confirmar upload no bucket privado e URL assinada temporária.
- [ ] Testar status, cancelamento, falha e retry.
- [ ] Verificar fidelidade do produto e qualidade das cenas; rejeitar resultados que inventem detalhes ou deformem o item.

## 5. Teste no Android
- [ ] Entrar no app pelo Samsung Galaxy A54 5G.
- [ ] Colar link de produto e preparar roteiro/cenas.
- [ ] Iniciar job remoto e acompanhar estados reais.
- [ ] Fechar e reabrir o navegador; retomar o job sem duplicá-lo.
- [ ] Assistir ao MP4, baixar e compartilhar.
- [ ] Testar em rede móvel e Wi-Fi, incluindo perda e retomada de conexão.

## Critério final
Somente depois de todas as etapas críticas acima passarem, habilitar a flag do motor generativo na aplicação. Até lá, o compositor local de imagens deve continuar identificado como prévia/composição, não como geração realista.
