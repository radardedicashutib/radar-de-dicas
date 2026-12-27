# Carregamento do denoiser treinado

`trained_video_denoiser.py` instancia a arquitetura neural própria com as
dimensões configuradas e carrega apenas pesos locais cujo manifesto SHA-256
seja válido. O carregamento usa `weights_only=True` e exige correspondência
estrita dos parâmetros.

O carregador não baixa modelos e não considera o sistema pronto para produção.
O denoiser ainda precisa de condicionadores compatíveis, autoencoder treinado,
dataset de clipes autorizado e avaliação de geração ponta a ponta.
