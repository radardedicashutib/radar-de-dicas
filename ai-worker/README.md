# Worker de IA de vídeo

Estrutura inicial da camada de execução do motor generativo próprio, separada do compositor MP4 do navegador.

## Estado atual

**Não é um servidor de geração e não contém um modelo instalado.** O adaptador de modelo não está configurado. A fila em `job_queue.py` é somente uma referência em memória para desenvolvimento local; ela perde os trabalhos ao reiniciar e não serve para produção.

## Arquivos

- `worker.py`: contrato de entrada, validação e interface `VideoModelAdapter`.
- `scene_generator.py`: converte o plano de cenas em payload, valida o trabalho persistido e encaminha as cenas ao worker local; não chama serviços hospedados.
- `test_scene_generator.py`: testes do contrato entre payload, worker e adaptador local.
- `wan22_backend.py`: adaptador estrito para o pipeline Wan2.2 TI2V-5B instalado localmente; exige uma função de inferência real injetada e não baixa pesos nem simula geração.
- `test_wan22_backend.py`: testes de validação, falha segura e delegação do adaptador Wan2.2.
- `model_runtime.py`: fronteira de inferência local em GPU, sem download automático de pesos nem API hospedada; exige backend e checkpoint instalados no servidor do projeto.
- `local_model_adapter.py`: conecta o contrato de cenas do worker ao runtime local e ao downloader de imagem, enviando a referência real ao backend.
- `test_local_model_adapter.py`: testes da ponte entre imagem do produto, cena e runtime local.
- `doctor.py`: diagnóstico somente de leitura de Python, FFmpeg, FFprobe, NVIDIA/nvidia-smi e PyTorch/CUDA; não instala nada e nunca declara o modelo pronto.
- `test_doctor.py`: testes do diagnóstico local.
- `runtime_preflight.py`: pré-verificação de diretório, manifesto, presença e SHA-256 de todos os shards dos pesos, licença declarada, suporte imagem-para-vídeo, formato vertical e CUDA; não substitui benchmark.
- `local_benchmark.py`: mede tempo de inferência, tamanho de saída e hash de cada cena gerada por um backend local injetado; não baixa nem escolhe modelos.
- `test_local_benchmark.py`: testes do benchmark com backend simulado.
- `test_runtime_preflight.py`: testes de manifesto, licença, caminho seguro dos pesos e GPU.
- `test_model_runtime.py`: testes do contrato local e da falha segura sem modelo instalado.
- `scene_planner.py`: roteiros determinísticos para UGC, POV, Review, Unboxing, Viral, Ads, Vendas e Apresentador, com regras explícitas de fidelidade ao produto.
- `test_scene_planner.py`: testes de duração, estilos e restrições de fidelidade.
- `safe_download.py`: downloader HTTPS de imagens com allowlist explícita, validação DNS/IP público, bloqueio de redirecionamentos, limite de bytes e conferência de assinatura/MIME.
- `test_safe_download.py`: testes do downloader com DNS e HTTP simulados.
- `test_worker.py`: testes de validação e falha segura.
- `job_queue.py`: estados, limite de trabalhos ativos por usuário, isolamento por proprietário e cancelamento para protótipo local.
- `pipeline.py`: orquestração por interfaces da geração de cenas, composição MP4, validação, upload e confirmação do outbox (sem adaptadores reais conectados).
- `ffmpeg_composer.py`: compositor local que normaliza e une cenas MP4 geradas pelo modelo em vídeo vertical 576×1024; requer FFmpeg instalado no worker.
- `test_ffmpeg_composer.py`: testes do compositor com execução FFmpeg simulada.
- `result_storage.py`: validação do MP4 privado e contrato de URL assinada.
- `supabase_storage.py`: adaptador HTTP para upload, HEAD e URL assinada do Supabase Storage; credencial somente no ambiente privado.
- `supabase_repository.py`: adaptador PostgREST para consultar jobs, atualizar estado e reivindicar/confirmar/reagendar eventos outbox.
- `runner.py`: loop de polling com lote, lease, espera sem busy-loop e parada graciosa; recebe pipeline e adaptadores por injeção.
- `test_runner.py`: testes do polling e processamento de lotes com dependências simuladas.
- `test_supabase_repository.py`: testes com HTTP simulado.
- `test_supabase_storage.py`: testes do adaptador com rede simulada.
- `test_job_queue.py`, `test_pipeline.py`, `test_result_storage.py`: testes unitários com dependências simuladas.

## Testes

Com Python 3:

```bash
cd ai-worker
python -m unittest -v
```

## Perfis de capacidade

As faixas de VRAM são apenas planejamento. A compatibilidade real depende do checkpoint, quantização, resolução, frames, duração, batch e offload. Não comprar hardware antes de benchmark.

## Próximas etapas

1. Substituir a fila em memória por fila persistente e banco com isolamento por usuário.
2. Implementar autenticação serviço-a-serviço e limites por plano.
3. Instalar runtime/modelo licenciado em GPU privada sob controle do projeto.
6. Reforçar o downloader seguro contra rebind de DNS, além de allowlist, limite de bytes e validação MIME.
7. Aplicar as migrações no Supabase, validar armazenamento privado, URLs temporárias, retries e observabilidade.
8. Só habilitar geração após instalar o modelo, executar benchmark real e concluir testes de segurança e fidelidade.

Nenhum vídeo realista é gerado por este protótipo.
