# Worker de IA de vídeo

Este diretório define a camada de execução do motor generativo próprio, separada do compositor MP4 do navegador.

## Estado

**Ainda não é um servidor de geração.** O adaptador de modelo não está instalado, portanto o worker permanece indisponível e falha de forma explícita. Não há geração simulada, chamada para API externa ou dependência de SaaS.

## Arquivos

- `worker.py`: validação de pedidos e interface `VideoModelAdapter`.
- `test_worker.py`: testes do contrato e da regra de falha segura.

## Executar testes

Com Python 3:

```bash
cd ai-worker
python -m unittest -v
```

## Próxima implementação

1. Criar downloader seguro para referências HTTPS, com allowlist de domínios, bloqueio de IP privado após resolução DNS, limite de bytes e validação real do tipo de arquivo.
2. Selecionar e instalar o runtime do modelo em máquina GPU controlada pelo projeto.
3. Implementar um adaptador concreto de `VideoModelAdapter` e executar benchmark de VRAM, resolução, duração e latência.
4. Integrar fila persistente, armazenamento privado e autenticação serviço-a-serviço.
5. Só então expor o worker ao backend; nunca publicar a porta GPU diretamente na internet.

O código atual valida a forma do pedido e estabelece a interface; não baixa imagens nem gera vídeo.
