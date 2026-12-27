# Pré-validação de dados para treino local

O módulo training_preflight.py verifica os lotes antes de iniciar o treino do autoencoder espacial.

## Contrato

- Lotes RGB no formato PyTorch [B, 3, H, W].
- Valores finitos e normalizados no intervalo [0, 1].
- Dimensões mínimas padrão de 16 × 16.
- Pelo menos um lote em treino e um em validação.
- IDs de origem/sessão obrigatórios e sem interseção entre treino e validação.

A separação por origem reduz vazamento entre conjuntos, mas a responsabilidade por informar IDs corretos e comprovar licença/consentimento permanece com quem fornece os dados.

## Uso

O preflight recebe os lotes locais e devolve train_batches e validation_batches validados. Passe esses dois resultados para train_frame_autoencoder.

O preflight apenas valida dados e retorna training_performed=False. Ele não treina, não baixa datasets, não instala dependências e não declara que o modelo está pronto para gerar vídeo.
