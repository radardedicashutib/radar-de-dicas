# Worker de IA de vídeo

Estrutura inicial da camada de execução do motor generativo próprio, separada do compositor MP4 do navegador.

## Estado atual

**Não é um servidor de geração e não contém um modelo instalado.** O worker falha explicitamente quando o adaptador não está configurado. Não há geração simulada nem chamadas para API comercial externa.

## Arquivos

- `worker.py`: contrato de entrada, validação e interface `VideoModelAdapter`.
- `test_worker.py`: testes de validação e de falha segura.

## Testes

Com Python 3:

```bash
cd ai-worker
python -m unittest -v
```

## Perfis de capacidade para planejamento

Os perfis no código (16, 24, 48 e 80 GB de VRAM) são faixas para organizar testes, não recomendações de compra nem garantias de que determinado modelo rode. A VRAM real depende do checkpoint, quantização, resolução, número de frames, duração, batch e offload. Não comprar hardware antes de escolher um modelo licenciado e medir um benchmark reproduzível.

## Próximas etapas

1. Escolher modelo e licença após análise técnica.
2. Obter/contratar ambiente GPU privado sob controle do projeto.
3. Medir memória, tempo de geração, qualidade e custo por vídeo.
4. Implementar downloader seguro com allowlist, bloqueio de IP privado após DNS, limite de bytes e validação MIME.
5. Implementar fila persistente, armazenamento privado e autenticação entre backend e worker.
6. Só habilitar geração quando todos os testes de segurança e fidelidade forem aprovados.

A interface de modelo e os testes existem; ainda não há runtime de IA ou infraestrutura GPU.
