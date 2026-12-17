# Modelo RNNoise (`voz.rnnn`)

- Arquivo: `sh.rnnn` ("somnolent-hogwash", 2018-09-01), renomeado para `voz.rnnn`.
- Feito para: fala (sinal) com ruído de gravação (ruído), segundo a tabela do autor.
- Autor: Gregor Richards (rnnoise-nu), sobre o RNNoise da Xiph.Org (BSD-3-Clause).
- Origem: https://github.com/richardpl/arnndn-models (cópia) · https://github.com/GregorR/rnnoise-models (original).
- Licença: o autor declara que os modelos não são obra criativa e por isso não estão sujeitos a direitos autorais
  ("none of this work is creative and thus none of it is subject to copyright"). O código do RNNoise é BSD-3-Clause.
- Uso: filtro `arnndn` do ffmpeg em `scripts/tratar_voz.py`, quando o DeepFilterNet não está instalado.
