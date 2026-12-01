# Paradigma Imperativo (Python)

Implementação dos efeitos de áudio digital utilizando **estado mutável** e controle de fluxo explícito por índices (`for i in range(...)`), alterando os buffers diretamente **no lugar (*in-place*)**.

## Como Executar
Na raiz do repositório:
```bash
python codigo/python_imperativo/efeitos_imperativo.py
```

## Arquivos Gerados
- `audios/imperativo/imp_ganho.wav` — Ganho de `-6,0 dB` (`fator ≈ 0.501187`)
- `audios/imperativo/imp_fade.wav` — Fade In linear (`0–2 s`) e Fade Out linear (`14–16 s`)
- `audios/imperativo/imp_delay.wav` — Delay regular sincronizado (`500 ms`, `-6,0 dB`, `3` ecos), percorrendo o buffer em ordem reversa (`n-1` até `0`) para preservar `O(1)` de memória auxiliar sem sobrescrever amostras passadas
- `audios/imperativo/imp_cadeia.wav` — Cadeia sequencial mutável (`Ganho -> Delay -> Fade`)
- `dados_comparacao/imperativo_metricas.json` — Tempos médios de execução (`ms`) e contagem de LOC
