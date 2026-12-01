# Comparação entre Paradigmas — Métricas Consolidadas

> Gerado por `dados_comparacao/medir_paradigmas.py` em 2026-11-30 22:58. Execute o script novamente para atualizar.

## 1. Tempo de execução (ms) — média ± desvio padrão, 15 rodadas

| Efeito | Imperativo (Python) | Funcional (Python) | Orientado a Objetos (Java) | Funcional / Imperativo |
| :--- | ---: | ---: | ---: | ---: |
| Ganho (-6 dB) | 43,99 ± 0,92 | 209,46 ± 1,69 | 1,22 ± 0,10 | 4,76× |
| Fade In/Out (2 s) | 21,36 ± 0,25 | 140,68 ± 2,33 | 0,78 ± 0,04 | 6,59× |
| Delay (500 ms, 3 ecos) | 306,98 ± 2,29 | 679,87 ± 5,21 | 23,98 ± 0,19 | 2,21× |
| Normalização (-1 dBFS) | — | 107,06 ± 0,79 | — | — |
| Filtro passa-baixas (1 kHz) | — | — | 2,33 ± 0,04 | — |
| Cadeia completa | 371,69 ± 12,35 | 1041,59 ± 9,11 | 28,49 ± 0,59 | 2,80× |

**—** = efeito não previsto para o paradigma em `PARAMETROS.md`; **pendente** = medição ainda não disponível. Razão > 1 indica que o Funcional foi mais lento. Mínimo e máximo de cada efeito estão em `comparacao_paradigmas.csv`.

## 2. Linhas de código efetivas (LOC)

| Paradigma | Linguagem | Arquivo(s) | LOC efetivas | Fonte |
| :--- | :--- | :--- | ---: | :--- |
| Imperativo | Python | `codigo/python_imperativo/efeitos_imperativo.py` | 171 | contagem automática |
| Funcional | Python | `codigo/python_funcional/efeitos_funcional.py` | 156 | contagem automática |
| Orientado a Objetos | Java | `codigo/java_oo/**/*.java` | 339 | contagem automática (8 arquivos) |
| Lógico (informativo) | Prolog | `codigo/prolog_logico/tempo_musical.pl` | 62 | contagem automática |

LOC efetivas = linhas do módulo completo (efeitos + E/S + medição), excluindo linhas em branco, comentários e docstrings. O Prolog é informativo: não processa áudio, apenas regras de tempo musical.

## 3. Ambiente de execução

- **Data:** 2026-11-30 22:58
- **Python:** CPython 3.12.10 (64bit)
- **Sistema operacional:** Windows-11-10.0.26300-SP0
- **CPU:** AMD64 Family 23 Model 96 Stepping 1, AuthenticAMD (12 núcleos lógicos)
- **Entrada:** `audios/original/audio_original.wav` — 705600 amostras, 44100 Hz, mono 16-bit
- **Java (OO):** Orientado a Objetos (Java 21.0.13.1 - interface Efeito e RackDeEfeitos)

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
