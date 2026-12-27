# Worker de IA de vídeo

Camada privada de execução do motor generativo do ROBÔ CRIADOR DE VÍDEOS VIRAIS. O worker é separado do compositor legado que roda no navegador.

## Estado real do projeto

**Ainda não existe geração generativa operacional.** O repositório contém contratos, fila persistente no Supabase, API autenticada, adaptadores e testes. Não há modelo generativo próprio treinado, checkpoint próprio instalado nem backend de inferência real validado; portanto, o runner de produção ainda não deve ser iniciado e a flag de IA no frontend deve permanecer desligada.

## Componentes existentes

- `worker.py`: contratos, validação e interface do gerador.
- `scene_planner.py`: roteiros determinísticos para estilos comerciais.
- `model_runtime.py`: fronteira de inferência local; exige backend e pesos instalados.
- `local_benchmark.py`: mede tempo, tamanho e hash das saídas de um backend local real.
- `ffmpeg_composer.py` e `ffprobe_validator.py`: composição e validação técnica dos MP4.
- `pipeline.py`: orquestra geração, composição, validação, armazenamento e confirmação da fila. Antes de compor, exige correspondência exata entre cenas solicitadas e retornadas e valida cada MP4 de cena com FFprobe (H.264, 576×1024 e duração dentro da tolerância); depois valida novamente o MP4 final.
- `runner.py`: loop de polling com lease, retries e parada graciosa.
- `doctor.py`: diagnóstico somente de leitura do computador candidato.

## Seis etapas de finalização profissional adicionadas

1. `final_timeline.py`: valida ordem, duração, origem permitida e sobreposição das cenas antes da montagem.
2. `subtitle_builder.py`: gera legendas SRT temporizadas, verificando texto, duração e sobreposição.
3. `audio_mix_plan.py`: valida plano de narração e música, ganhos e fades.
4. `audio_muxer.py`: usa FFmpeg local para incorporar narração e música ao MP4; recebe os bytes de áudio já produzidos, não gera voz nem música.
5. `final_export_qa.py`: aplica critérios de exportação H.264, 576x1024, duração esperada e faixa de áudio.
6. `render_package.py`: cria manifesto JSON com hashes SHA-256 do MP4 final e das legendas.

Esses componentes são ferramentas de finalização e QA. Os testes cobrem timeline, SRT, plano de áudio, mux local, critérios de exportação e manifesto de entrega. Ainda precisam ser conectados ao runtime generativo próprio e a uma fonte real de narração/música; não afirmam que o modelo já cria apresentadores, demonstrações de produto ou áudio automaticamente.


## Dez etapas adicionais de construção própria

1. `render_contract.py`: contrato único de resolução vertical, FPS, duração e quantidade de cenas.
2. `asset_integrity.py`: confere tamanho e SHA-256 dos arquivos locais de referência antes da composição.
3. `scene_continuity.py`: bloqueia troca acidental da referência do produto, do apresentador ou do formato entre cenas.
4. `local_runtime_contract.py`: valida pesos e configuração presentes dentro do diretório autorizado do modelo local; não baixa artefatos.
5. `finalization_bundle.py`: reúne muxagem local, QA e manifesto num único ponto de finalização; exige metadados reais do FFprobe e não sintetiza voz/música.
6. `storyboard_contract.py`: valida roteiro comercial com gancho, demonstração visual do produto e CTA.
7. `audio_asset_guard.py`: reconhece assinaturas de formatos de áudio antes de entregá-los ao FFmpeg local.
8. `render_provenance.py`: gera trilha reproduzível com versão do motor, revisão do modelo, seed e hashes, sem guardar o prompt em texto.
9. `compute_budget.py`: impede solicitações locais que excedam limites configurados de quadros, resolução ou memória estimada.
10. `local_dependency_check.py`: verifica a presença de FFmpeg e FFprobe já instalados; não baixa nem instala dependências.

Cada etapa possui um arquivo de teste próprio. Esses módulos são contratos e proteções de engenharia, não um modelo generativo treinado. A checagem de continuidade depende de identificadores/hash fornecidos pelo futuro gerador; ela não consegue, sozinha, provar visualmente que um rosto ou produto permaneceu igual. O contrato de runtime apenas verifica arquivos locais; não cria pesos nem executa inferência.


## Dez etapas do núcleo de modelo próprio

1. `model_capability.py`: declara e valida se um modelo instalado aceita imagem de referência e gera vídeo no perfil vertical.
2. `checkpoint_manifest.py`: confere hashes dos pesos locais e bloqueia arquivos ausentes, alterados ou fora da pasta autorizada.
3. `inference_request.py`: valida os parâmetros de cada pedido de inferência, incluindo seed e hash da imagem do produto.
4. `inference_result.py`: confere se o MP4 retornado corresponde ao pedido, à seed, à resolução e à duração esperadas.
5. `model_training_config.py`: valida uma configuração reprodutível de treinamento sem exigir framework de ML.
6. `training_run_manifest.py`: registra configuração, hash do dataset, revisão do código e início do treino.
7. `model_safety_policy.py`: bloqueia rede, código remoto, download automático e pesos sem verificação de hash.
8. `scene_output_quality.py`: aplica verificações estruturais de codec, resolução, duração e faixa de vídeo.
9. `training_dataset_gate.py`: exige quantidade mínima configurável de amostras, consentimento, licença e divisão do dataset.
10. `product_reference_guard.py`: reconhece JPEG, PNG e WebP e calcula hash da referência do produto antes do condicionamento.

Esses módulos preparam e protegem a futura inferência e o treinamento. **Não treinam um modelo nem produzem vídeo por conta própria.** O treinamento real ainda depende de dataset autorizado, arquitetura neural implementada, pesos iniciais próprios/licenciados e hardware local compatível.

## Testes automatizados

Com Python 3.11:

```bash
cd ai-worker
python -m unittest discover -v -p "test_*.py"
```

O workflow GitHub Actions `AI video worker tests` executa testes do worker, do núcleo de IA e checagem de sintaxe do JavaScript. A validação individual das cenas foi integrada ao pipeline e coberta por testes de contagem divergente e mídia inválida; os testes unitários usam validadores simulados e não substituem uma geração real com modelo e FFprobe no worker privado.

## O que falta para a geração profissional real

- Desenvolver e treinar o modelo generativo próprio de vídeo e validar consistência temporal, apresentador humano e fidelidade do produto.
- Implementar extração visual real e benchmark em hardware controlado, sem dependência de API hospedada.
- Implementar geração local de narração em português e seleção/licenciamento de música.
- Integrar o plano de cenas, áudio, legendas e QA ao pipeline de ponta a ponta.
- Validar o MP4 real com FFprobe, escuta de áudio e revisão visual antes de liberar download.
- Só habilitar a geração no estúdio depois de todos os gates passarem.

**Um commit no GitHub não instala modelo, não treina pesos, não aplica migrations e não publica Edge Functions.** Não apresentar o compositor de fotos/Canvas como IA generativa.
