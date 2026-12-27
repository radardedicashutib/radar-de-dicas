# Entrega do dataset autorizado — motor neural próprio

## Estado
O repositório já possui validação de manifesto, hashes SHA-256, auditoria de duplicidade, divisão por origem e pré-validação de lotes. **Nenhum dataset real foi fornecido ou aprovado neste ambiente.** Não inventar amostras, não baixar dataset público automaticamente e não usar imagens de produtos de terceiros sem autorização.

## O que precisa ser entregue
Colocar os arquivos originais numa pasta local privada, fora do GitHub, por exemplo `/srv/robo-video-dataset/`. Incluir somente:
- vídeos/imagens próprios ou com autorização documentada para treinamento;
- apresentadores que deram consentimento documentado para uso e treinamento;
- produtos e cenas que o projeto tem direito de usar;
- diversidade de iluminação, ângulos, movimentos, mãos, demonstração e cenários;
- arquivos sem dados pessoais desnecessários.

O consentimento precisa cobrir especificamente treinamento de modelo, não apenas publicação do vídeo. Para cada arquivo, registrar a origem, licença/termo, consentimento e responsável que verificou os documentos. O campo booleano `consent: true` é uma declaração de metadados, não prova jurídica.

## Estrutura local sugerida
```text
/srv/robo-video-dataset/
  manifest.json
  media/
    sample-0001.mp4
    sample-0002.mp4
```

## Manifesto mínimo
Copie e preencha os campos com dados reais. O SHA-256 deve ser calculado sobre o arquivo real. Não use exemplos como se fossem dados existentes.

```json
{
  "schema_version": 1,
  "dataset_id": "robo-video-approved-v1",
  "samples": [
    {
      "id": "sample-0001",
      "split": "train",
      "media_path": "media/sample-0001.mp4",
      "sha256": "PREENCHER_COM_SHA256_REAL_DE_64_CARACTERES",
      "media_type": "video",
      "source": "PREENCHER_ORIGEM_E_RESPONSAVEL",
      "license": "PREENCHER_TERMO_OU_LICENCA",
      "consent": false,
      "tags": ["product-demo", "portrait"],
      "group_id": "session-0001"
    }
  ]
}
```

## Verificações locais
Executar no computador autorizado, depois de inserir os arquivos reais:
```bash
cd ai-core
python dataset_report.py /srv/robo-video-dataset/manifest.json
```

O relatório verifica arquivos, hashes, tipos, divisões, duplicidade e metadados. Não comprova consentimento, licença, qualidade visual nem aptidão para treinamento. Revisar manualmente os documentos de autorização antes de mudar consent para true.

## Critérios mínimos antes do treino
1. Manifesto íntegro e todos os hashes conferidos.
2. Consentimento e direitos de treinamento verificados por responsável.
3. Origem/sessão agrupada numa única divisão para evitar vazamento.
4. Divisões train, validation e test não vazias e sem duplicatas.
5. Inspeção visual humana de amostras, resolução, movimento e conteúdo.
6. Dataset compatível com a arquitetura escolhida; imagens estáticas não substituem vídeos com movimento para aprender coerência temporal.
7. Backup privado e controle de acesso aos arquivos.

## Treinamento
O autoencoder espacial/framewise e o denoiser latente existentes são protótipos de pesquisa, não um gerador completo de vídeo comercial. Antes de treinar o denoiser, é necessário um codificador/decodificador compatível e um processo validado de extração de latentes e condicionamento. Não afirmar que treino de reconstrução de quadros equivale a geração temporal.

## Bloqueios que permanecem externos ao repositório
- Dataset real e documentos de autorização.
- Computador/GPU disponível e diagnóstico de CUDA/VRAM.
- Execução do treinamento nesse hardware.
- Pesos próprios resultantes do treinamento.
- Backend local real e inferência de vídeo.
- Revisão humana de rosto, movimento, áudio e fidelidade do produto.
- Credenciais e implantação Supabase/worker no ambiente privado.

Não colocar vídeos privados, credenciais, chaves, pesos ou dados pessoais no repositório Git.
