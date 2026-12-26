# Seleção inicial do modelo local de vídeo

## Decisão técnica provisória

Candidato inicial para prova de conceito: **Wan2.2-TI2V-5B**, usando a tarefa oficial text-image-to-video (TI2V), com a imagem do produto como referência.

Motivos:
- O repositório oficial disponibiliza o TI2V-5B para geração a partir de texto e imagem.
- A documentação oficial informa saída 720p a 24 FPS.
- A documentação oficial indica GPU com pelo menos 24 GB de VRAM para a execução single-GPU descrita.
- A família Wan2.2 é distribuída com pesos e código para execução local; isso é compatível com a direção de infraestrutura própria do projeto.

Referência oficial: https://github.com/Wan-Video/Wan2.2

## Importante sobre licença

Antes de baixar pesos para uso comercial, registrar no inventário a licença exata do repositório e do checkpoint que será utilizado, guardar uma cópia do arquivo de licença e validar as condições aplicáveis ao produto comercial. Não presumir que todos os checkpoints ou componentes auxiliares tenham termos idênticos.

## Hardware: não comprar ainda

O número de 24 GB é o requisito publicado para a configuração single-GPU TI2V-5B documentada; não é garantia de velocidade, estabilidade ou qualidade no nosso pipeline. A máquina também precisará de RAM, armazenamento rápido, CPU e versão compatível de CUDA/PyTorch. Só aprovar hardware após benchmark com uma cena real do nosso fluxo.

## Integração planejada

1. Instalar o código oficial Wan2.2 em ambiente isolado no worker GPU.
2. Baixar o checkpoint TI2V-5B somente após a revisão de licença e espaço em disco.
3. Executar uma inferência manual de imagem-para-vídeo com uma imagem de teste.
4. Medir VRAM máxima, tempo, dimensões, duração e taxa de falha.
5. Criar um adaptador que implemente `LocalVideoBackend`, chamando o runtime local sem shell e sem API hospedada.
6. Validar o MP4 com FFprobe antes de conectá-lo ao pipeline persistente.
7. Só então habilitar um teste ponta a ponta com uma conta de teste.

## Limites conhecidos

- Wan2.2-TI2V-5B é um modelo de terceiros com pesos abertos, não um modelo treinado originalmente por este projeto.
- A infraestrutura, interface, pipeline, filas, regras comerciais e futura camada de modelos continuam sob controle do projeto.
- O modelo pode alterar detalhes do produto durante a animação. A fidelidade deve ser medida e não pode ser prometida sem testes.
- A primeira prova de conceito deve gerar uma cena curta; quatro cenas serão habilitadas depois que a primeira passar nos critérios de qualidade.
- Não há download de pesos, instalação de GPU, custo de nuvem ou ativação de serviço realizada por este documento.

## Critérios de aceite da primeira cena

- A imagem de referência correta é usada.
- O resultado é MP4 válido, H.264, vertical e com duração dentro do limite.
- Não há artefatos críticos, deformação grosseira nem alteração visível de cor/forma do produto.
- O worker registra tempo, VRAM máxima, dimensões, duração e hash do resultado.
- Nenhuma chave de serviço ou credencial aparece no frontend, logs ou repositório.
