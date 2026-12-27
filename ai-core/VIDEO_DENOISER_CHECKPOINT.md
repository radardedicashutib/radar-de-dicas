# Persistência do denoiser de difusão

O treinamento local em `train_video_diffusion.py` agora aceita `output_directory`.
Quando informado, salva somente o `state_dict` do denoiser próprio e gera
`video-denoiser-manifest.json` com identidade da arquitetura e SHA-256 do checkpoint.

O teste automatizado executa um treino sintético pequeno quando PyTorch está
disponível e verifica a integridade do arquivo com `model_checkpoint_io.verify_checkpoint`.
Esse teste valida o contrato de treino e persistência; não comprova qualidade
generativa nem prontidão para produção.

A saída continua marcada como `video_generation_ready=False`: o condicionador,
o autoencoder espacial/temporal e a avaliação de clipes reais ainda precisam
ser compatibilizados antes de liberar geração de vídeo.
