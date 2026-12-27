# Núcleo próprio de IA — ROBÔ CRIADOR DE VÍDEOS VIRAIS

## Objetivo
Construir gradualmente modelos, dados, ferramentas e runtime sob controle do projeto. Não usar APIs de geração, inferência hospedada ou serviços externos como dependência do produto.

## Princípios
- Código do projeto e formatos de dados versionados neste repositório.
- Execução local/infraestrutura controlada pelo projeto.
- Nenhum envio de imagens, vídeos ou dados de clientes para treinamento sem consentimento e base legal.
- Separar dados de treino, validação e teste por origem/sessão para reduzir vazamento.
- Registrar licença, proveniência, consentimento e hashes dos arquivos.
- Não habilitar geração real até existir um modelo treinado/validado e benchmark reproduzível.
- Não chamar composição procedural de IA generativa.

## Etapas de desenvolvimento
1. Contratos de dados e manifesto verificável (implementação inicial).
2. Ferramentas próprias de curadoria, validação e divisão de datasets.
3. Baselines próprios e testes de qualidade/reprodutibilidade.
4. Pesquisa de arquitetura e treinamento de modelos pequenos em hardware disponível.
5. Avaliação de fidelidade de produto, movimento, anatomia e consistência temporal.
6. Runtime próprio e integração ao estúdio, somente após benchmarks.
7. Escala gradual conforme capacidade computacional gratuita disponível.

## Limites atuais
Este núcleo ainda não contém um modelo generativo treinado. Um manifesto válido comprova apenas integridade e metadados, não qualidade, direitos de uso ou capacidade de gerar vídeo. Não há dependência de Wan2.2 neste núcleo novo; o adaptador legado permanece isolado até substituição validada.

## Formato do manifesto
JSON UTF-8 com:
- schema_version: versão do contrato.
- dataset_id: identificador estável.
- samples: lista de registros com id, split, media_path, sha256, media_type, source, license, consent e tags.
- splits permitidos: train, validation, test.
- media types permitidos: image, video.
- caminhos relativos, sem traversal, URLs ou caminhos absolutos.
