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
- `pipeline.py`: orquestra geração, composição, validação, armazenamento e confirmação da fila.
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

## Testes automatizados

Com Python 3.11:

```bash
cd ai-worker
python -m unittest discover -v -p "test_*.py"
```

O workflow GitHub Actions `AI video worker tests` executa testes do worker, do núcleo de IA e checagem de sintaxe do JavaScript.

## O que falta para a geração profissional real

- Desenvolver e treinar o modelo generativo próprio de vídeo e validar consistência temporal, apresentador humano e fidelidade do produto.
- Implementar extração visual real e benchmark em hardware controlado, sem dependência de API hospedada.
- Implementar geração local de narração em português e seleção/licenciamento de música.
- Integrar o plano de cenas, áudio, legendas e QA ao pipeline de ponta a ponta.
- Validar o MP4 real com FFprobe, escuta de áudio e revisão visual antes de liberar download.
- Só habilitar a geração no estúdio depois de todos os gates passarem.

**Um commit no GitHub não instala modelo, não treina pesos, não aplica migrations e não publica Edge Functions.** Não apresentar o compositor de fotos/Canvas como IA generativa.
