# Aceite mobile — Samsung Galaxy A54 5G

## Objetivo

O ROBÔ CRIADOR DE VÍDEOS VIRAIS deve ser utilizável no Samsung Galaxy A54 5G pelo navegador móvel. O celular é um cliente do estúdio: envio de referências, configuração, acompanhamento, prévia e download. O treinamento pesado e a inferência generativa permanecem no worker privado compatível; não presumir que o A54 execute o treinamento.

## Seis etapas de aceite mobile

1. **Abertura e layout:** abrir a aplicação em navegador Android atualizado; conferir viewport, rolagem vertical, ausência de rolagem horizontal e leitura em largura estreita.
2. **Toque e formulários:** validar campos com teclado aberto, botões com área de toque confortável, seleção de estilo e navegação sem controles cortados.
3. **Arquivos de referência:** escolher imagens e vídeos pela galeria/gerenciador de arquivos; validar tipos, tamanho, cancelamento e mensagens de erro sem perder os dados já preenchidos.
4. **Rede e continuidade:** testar rede lenta, perda temporária de conexão, retorno à aba e repetição segura de consulta; nunca duplicar um trabalho por retry do cliente.
5. **Prévia, biblioteca e MP4:** testar reprodução com `playsinline`, salvar/abrir a biblioteca local, baixar MP4 e conferir que o arquivo pode ser aberto fora do navegador.
6. **Privacidade e aceite final:** confirmar que chaves privilegiadas não chegam ao aparelho, que o celular não recebe pesos do modelo, que o worker mantém a flag de IA desligada até o aceite real e registrar navegador, versão, resultado e evidência de cada teste.

## Critérios de aprovação

- Nenhum conteúdo essencial fica fora da tela em orientação retrato.
- Seletores de arquivo abrem a galeria/gerenciador do Android.
- A interface continua utilizável com teclado virtual e em conexão instável.
- A biblioteca local informa claramente que os vídeos ficam salvos naquele navegador/aparelho; backup é necessário para transferência.
- Um MP4 só é considerado aprovado após validação real de reprodução, codec, resolução, duração e áudio.
- Não declarar compatibilidade final com o A54 até executar os seis testes no aparelho físico.

## Estado atual

A interface já inclui viewport responsivo, regras de layout para telas estreitas, seletores de arquivo, prévia `playsinline`, biblioteca local IndexedDB e download MP4. Esses elementos foram inspecionados no código, mas ainda não foram testados fisicamente no Samsung Galaxy A54 5G. O motor generativo próprio continua desligado até existir backend treinado e validado.


## Continuidade de consulta em rede móvel

O frontend mantém o mesmo identificador do trabalho durante a espera. Se uma consulta de status falhar temporariamente por oscilação da rede, o estúdio tenta novamente até três vezes consecutivas, sem criar outro trabalho. Depois desse limite, informa o erro em vez de fingir que a geração continua. O trabalho persistido no servidor não é apagado por uma falha de consulta do navegador.

Essa proteção foi adicionada no cliente, mas a confirmação final exige teste no aparelho físico com Wi-Fi e rede móvel. O acompanhamento também ganhou uma referência local do ID do trabalho, separada por usuário autenticado, e um botão **Retomar acompanhamento**. Ao retomar, o cliente consulta o mesmo ID no servidor, sem criar um novo trabalho. Quando o servidor informa conclusão, o cliente valida o endereço HTTPS, baixa o MP4, verifica se o arquivo não está vazio nem acima de 200 MB, apresenta a prévia, habilita o download e tenta salvar uma cópia na biblioteca local. O ID é removido do armazenamento local após a recuperação do arquivo. Nenhum token, senha ou chave privilegiada é salvo. A retomada ainda depende de o usuário entrar novamente na mesma conta e de o backend estar habilitado. O teste de fechamento/reabertura do navegador, troca de conta, expiração do link de download e continuidade real ainda precisa ser executado no aparelho físico; não declarar o fluxo validado até esses testes.
