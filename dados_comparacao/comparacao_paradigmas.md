# Comparação entre Paradigmas — Métricas Consolidadas

> Gerado por `dados_comparacao/medir_paradigmas.py` em 2026-11-30 22:17. Execute o script novamente para atualizar.

## 1. Tempo de execução (ms) — média ± desvio padrão, 15 rodadas

| Efeito | Imperativo (Python) | Funcional (Python) | Orientado a Objetos (Java) | Funcional / Imperativo |
| :--- | ---: | ---: | ---: | ---: |
| Ganho (-6 dB) | 61,40 ± 8,59 | 237,92 ± 25,22 | pendente | 3,88× |
| Fade In/Out (2 s) | 22,92 ± 3,77 | 161,04 ± 15,13 | pendente | 7,03× |
| Delay (500 ms, 3 ecos) | 362,04 ± 32,32 | 814,19 ± 42,92 | pendente | 2,25× |
| Normalização (-1 dBFS) | — | 128,71 ± 18,71 | — | — |
| Filtro passa-baixas (1 kHz) | — | — | pendente | — |
| Cadeia completa | 431,60 ± 43,72 | 1235,46 ± 66,66 | pendente | 2,86× |

**—** = efeito não previsto para o paradigma em `PARAMETROS.md`; **pendente** = medição ainda não disponível. Razão > 1 indica que o Funcional foi mais lento. Mínimo e máximo de cada efeito estão em `comparacao_paradigmas.csv`.

## 2. Linhas de código efetivas (LOC)

| Paradigma | Linguagem | Arquivo(s) | LOC efetivas | Fonte |
| :--- | :--- | :--- | ---: | :--- |
| Imperativo | Python | `codigo/python_imperativo/efeitos_imperativo.py` | 171 | contagem automática |
| Funcional | Python | `codigo/python_funcional/efeitos_funcional.py` | 156 | contagem automática |
| Orientado a Objetos | Java | `codigo/java_oo/` | pendente | pendente |
| Lógico (informativo) | Prolog | `codigo/prolog_logico/tempo_musical.pl` | 62 | contagem automática |

LOC efetivas = linhas do módulo completo (efeitos + E/S + medição), excluindo linhas em branco, comentários e docstrings. O Prolog é informativo: não processa áudio, apenas regras de tempo musical.

## 3. Ambiente de execução

- **Data:** 2026-11-30 22:17
- **Python:** CPython 3.12.6 (64bit)
- **Sistema operacional:** Windows-11-10.0.26300-SP0
- **CPU:** Intel64 Family 6 Model 154 Stepping 3, GenuineIntel (16 núcleos lógicos)
- **Entrada:** `audios/original/audio_original.wav` — 705600 amostras, 44100 Hz, mono 16-bit
- **Java (OO):** pendente (aguardando oo_metricas.json)

## 4. Metodologia

- Imperativo e Funcional medidos no **mesmo processo**, mesmo interpretador e mesmo vetor de entrada, com `time.perf_counter()`; 1 execução de aquecimento por efeito e paradigma.
- Rodadas **intercaladas** entre os paradigmas, alternando quem executa primeiro, para neutralizar efeitos de ordem (cache, frequência da CPU).
- `gc.collect()` antes de cada rodada e coletor **desligado** durante a região cronometrada.
- **Imperativo:** a cópia do buffer (`list(original)`) fica **fora** do tempo, pois o buffer é alterado no lugar. **Funcional:** a mesma tupla imutável é reutilizada; a alocação das novas tuplas (inclusive as intermediárias do `compose`) é inerente ao paradigma e entra no tempo.
- Java (OO): tempos medidos pelo próprio módulo Java em JVM separada e importados de `oo_metricas.json`; a comparação com o Python deve considerar a diferença de runtime (JIT × interpretação).

## 5. Equivalência numérica (Imperativo × Funcional)

| Efeito | Diferença máxima absoluta entre as saídas |
| :--- | ---: |
| Ganho (-6 dB) | 0.000e+00 |
| Fade In/Out (2 s) | 0.000e+00 |
| Delay (500 ms, 3 ecos) | 0.000e+00 |
| Cadeia completa | 0.000e+00 |

Diferença zero confirma que os dois paradigmas fazem exatamente o mesmo processamento de sinal.
