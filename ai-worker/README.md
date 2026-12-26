# Worker de IA de vídeo

Camada privada de execução do motor generativo do ROBÔ CRIADOR DE VÍDEOS VIRAIS. O worker é separado do compositor legado que roda no navegador.

## Estado real do projeto

**Ainda não existe geração generativa operacional.** O repositório contém contratos, fila persistente no Supabase, API autenticada, adaptadores e testes. Não há checkpoint Wan2.2 instalado nem backend de inferência real validado; portanto, o runner de produção ainda não deve ser iniciado e a flag de IA no frontend deve permanecer desligada.

## Primeiro passo: diagnóstico da máquina

Na máquina que poderá hospedar o worker, na raiz do repositório, execute:

```bash
python ai-worker/doctor.py
```

O diagnóstico é somente de leitura. Informa versão do Python, FFmpeg/FFprobe, GPUs NVIDIA, memória total/livre quando disponível e visibilidade CUDA pelo PyTorch. Não instala pacotes, não baixa pesos e não conecta ao Supabase.

Compartilhe o JSON do resultado para decidir se a máquina atual é adequada. Não compre hardware com base apenas em estimativas: o candidato Wan2.2 TI2V-5B documenta uma configuração single-GPU com pelo menos 24 GB de VRAM, mas o desempenho e a compatibilidade do nosso pipeline precisam ser medidos.

## Componentes

- `worker.py`: contratos, validação e interface do gerador.
- `scene_planner.py`: roteiros determinísticos para UGC, POV, Review, Unboxing, Viral, Ads, Vendas e Apresentador.
- `scene_generator.py`: valida o payload persistido e encaminha as cenas ao worker.
- `model_runtime.py`: fronteira de inferência local; exige backend e pesos instalados.
- `wan22_backend.py`: adaptador estrito para pipeline Wan2.2 local injetado; não baixa pesos nem simula inferência.
- `local_model_adapter.py`: baixa a imagem de referência e encaminha bytes ao runtime.
- `safe_download.py`: downloader HTTPS com allowlist explícita, validação DNS/IP público e conexão fixada ao IP validado (mitiga DNS rebinding), proxy desativado, sem redirecionamentos, limite de bytes e validação de assinatura/MIME.
- `runtime_preflight.py`: verifica manifesto, presença e SHA-256 dos pesos, licença declarada, suporte I2V/vertical e CUDA; não substitui benchmark.
- `local_benchmark.py`: mede tempo, tamanho e hash das saídas de um backend local real.
- `ffmpeg_composer.py` e `ffprobe_validator.py`: composição e validação técnica dos MP4.
- `pipeline.py`: orquestra geração, composição, validação, armazenamento e confirmação da fila.
- `supabase_repository.py`, `supabase_storage.py`: adaptadores privados do banco e storage.
- `runner.py`: loop de polling com lease, retries e parada graciosa.
- `local_pipeline_factory.py`: composição dos adaptadores do worker.
- `doctor.py`: diagnóstico somente de leitura do computador candidato.
- Os arquivos `test_*.py`: testes unitários com dependências simuladas.

## Testes automatizados

Com Python 3.11:

```bash
cd ai-worker
python -m unittest discover -v -p "test_*.py"
```

O workflow GitHub Actions `AI video worker tests` executa esse comando a cada alteração em `ai-worker/**`.

## Caminho até a primeira geração real

1. Diagnosticar a máquina e confirmar GPU/CUDA, FFmpeg e FFprobe.
2. Revisar a licença exata do código e checkpoint antes de qualquer uso comercial.
3. Instalar o runtime oficial e os pesos em ambiente privado, sem expor porta de inferência.
4. Implementar e testar o adaptador concreto para a versão instalada do pipeline Wan2.2.
5. Executar preflight, uma inferência I2V real e benchmark; medir VRAM, duração, resolução e fidelidade do produto.
6. Aplicar e validar as seis migrations do Supabase e publicar a Edge Function com secrets protegidos.
7. Iniciar o worker persistente e validar isolamento de contas, retries, armazenamento privado e download.
8. Só então conectar a geração real ao estúdio e habilitar a flag.

**Um commit no GitHub não instala o modelo, não aplica migrations e não publica a Edge Function.** Não apresentar o compositor de fotos/Canvas como IA generativa.
