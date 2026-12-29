# Voice conversation / Conversa por voz

O robô/humanoide pode escutar e conversar **com consentimento explícito
e supervisor nomeado** — esta camada valida a conversa, não grava nada.

- Consentimento explícito (`True`) antes de ouvir; silêncio, `1` ou
  "yes" não contam.
- Sem gravação, sem voiceprint, sem identificação de rosto/voz, sem
  rastrear pessoa. O reconhecimento de fala é do fabricante; aqui só
  validamos a transcrição candidata (confiança, ambiguidade = vermelho,
  instrução perigosa = recusada).
- Palavras de parada PT/EN/ES e parada de emergência sempre param.
- Criança presente exige responsável nomeado; conversa com cliente
  exige supervisor nomeado aprovando o rascunho de resposta.
- A resposta é só rascunho: um humano aprova e fala/envia.
- Dica de língua PT/EN/ES nunca é certeza — pergunte à pessoa.

Módulo: `automation_voice_conversation.py` (offline, sem dependências).
Adaptadores sombra de fabricante (Unitree, UBTECH, ROS 2, MQTT):
`automation_manufacturer_adapters.py` — exemplos de interface, não
drivers certificados; piloto real exige adaptador do fabricante,
limites reais e parada de emergência física.
