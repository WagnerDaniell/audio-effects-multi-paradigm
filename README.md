# Processamento de Efeitos de Áudio em Múltiplos Paradigmas

Trabalho integrado das disciplinas de **Paradigmas da Programação** e **Sistemas Multimídia** — **UNINASSAU (Prof. Filipe Araujo)**.

O projeto implementa uma cadeia de processamento digital de sinais (DSP) sobre um áudio base padronizado (`WAV`, Mono, `44.100 Hz`, `16-bit PCM`, `120 BPM`, `16,0 s`, `705.600` amostras) sob quatro paradigmas de programação distintos, comparando desempenho, contagem de linhas de código (LOC) e fidelidade numérica das formas de onda frente às saídas de referência geradas no **Audacity**.

## Equipe
- **Wagner Daniel Malta Rodrigues** (`@WagnerDaniell`) — `wagnerdaniell06@gmail.com`
- **Sidney Cirino de Souza Filho** (`@SidneyCirinoSF`) — `sidneycirinosf@gmail.com`
- **Fabricio Batista de Araújo** (`@Cibr0`) — `fabriciobatista2005@gmail.com`
- **Pedro Henrique Vasconcellos Valença** (`@PedroValencav2`) — `pedrovalenca3@gmail.com`
- **Joalison Joaquim da Silva** (`@Joalison7`) — `joalisonalison970@gmail.com`

## Estrutura do Repositório
```text
audio-effects-multi-paradigm/
├── PARAMETROS.md              # Contrato técnico de dB, ms, s, BPM e fórmulas
├── audios/
│   ├── original/              # Áudio base (16s, WAV, Mono, 44.1 kHz, 120 BPM)
│   ├── imperativo/            # Saídas do paradigma Imperativo (Python)
│   ├── funcional/             # Saídas do paradigma Funcional (Python)
│   ├── oo/                    # Saídas do paradigma Orientado a Objetos (Java)
│   └── audacity/              # Saídas de referência geradas no Audacity
├── codigo/
│   ├── gerar_audio_original.py # Script gerador do áudio base WAV (16s, 120 BPM)
│   ├── python_imperativo/      # Laços for e estado mutável (in-place)
│   ├── python_funcional/       # Funções puras: map, reduce e compose
│   ├── java_oo/                # Interface Efeito, Ganho, Fade, Delay, Filtro e RackDeEfeitos
│   └── prolog_logico/          # Regras de BPM, compasso e delay sincronizado
├── dados_comparacao/          # Benchmarks de tempo de execução e contagem de LOC
├── prints_ondas/              # Prints comparativos Código vs. Audacity
└── paper/                     # Artigo científico no Modelo Oficial da SBC (4 a 6 págs)
```

> Consulte [`PARAMETROS.md`](./PARAMETROS.md) antes de implementar qualquer efeito ou exportar áudios no Audacity.

---

## Arquitetura dos 4 Paradigmas

| Paradigma | Linguagem | Diretório | Abordagem Arquitetural |
| :--- | :--- | :--- | :--- |
| **Imperativo** | Python | `codigo/python_imperativo/` | Iteração explícita (`for`) com mutação de estado *in-place* sobre buffers de amostras. |
| **Funcional** | Python | `codigo/python_funcional/` | Funções puras, imutabilidade, funções de alta ordem (`map`, `reduce`) e composição (`compose`). |
| **Orientado a Objetos** | Java | `codigo/java_oo/` | Contrato polimórfico via interface `Efeito`, encapsulamento e composição em `RackDeEfeitos`. |
| **Lógico** | SWI-Prolog | `codigo/prolog_logico/` | Inferência declarativa para cálculo de tempo em milissegundos a partir de BPM e subdivisões de compasso. |

---

## Matriz de Efeitos e Arquivos Gerados

| Efeito / Saída | Parâmetros Oficiais (`PARAMETROS.md`) | Imperativo (Python) | Funcional (Python) | OO (Java) | Audacity (Ref.) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Ganho** | `-6,0 dB` (`fator = 10^(-6/20) ≈ 0.501187`) | `imp_ganho.wav` | `func_ganho.wav` | `oo_ganho.wav` | `aud_ganho.wav` |
| **Fade In / Out** | `0–2 s` e `14–16 s` (`88.200` amostras lineares) | `imp_fade.wav` | `func_fade.wav` | `oo_fade.wav` | `aud_fade.wav` |
| **Delay** | `500 ms` (`22.050` amostras), `-6,0 dB`, `3` ecos | `imp_delay.wav` | `func_delay.wav` | `oo_delay.wav` | `aud_delay.wav` |
| **Normalização** | Pico alvo `-1,0 dBFS` (`alvo = 10^(-1/20) ≈ 0.891251`) | — | `func_normalizado.wav` | — | `aud_normalizado.wav` |
| **Filtro Passa-Baixas** | RC 1ª ordem, `fc = 1.000 Hz` (`6 dB/oitava`) | — | — | `oo_filtro.wav` | `aud_filtro.wav` |
| **Cadeia Completa** | `Ganho (-6 dB) → Delay (500 ms) → Fade In/Out (2 s)` | `imp_cadeia.wav` | `func_cadeia.wav` | `oo_cadeia.wav` | `aud_cadeia.wav` |

---

## Pré-requisitos
- **Python 3.10+** (bibliotecas padrão: `wave`, `struct`, `math`, `functools`)
- **Java JDK 17+** (utiliza apenas a API nativa `javax.sound.sampled`, sem dependências externas)
- **SWI-Prolog 9.0+** (`swipl` disponível no `PATH`)

---

## Como Executar (a partir da raiz do repositório)

### 0. Gerar Áudio Base Original *(opcional — já incluído em `audios/original/`)*
```bash
python codigo/gerar_audio_original.py
```

### 1. Python — Paradigma Imperativo
```bash
python codigo/python_imperativo/efeitos_imperativo.py
```
*Saídas geradas em `audios/imperativo/` (`imp_ganho.wav`, `imp_fade.wav`, `imp_delay.wav`, `imp_cadeia.wav`).*

### 2. Python — Paradigma Funcional
```bash
python codigo/python_funcional/efeitos_funcional.py
```
*Saídas geradas em `audios/funcional/` (`func_ganho.wav`, `func_normalizado.wav`, `func_fade.wav`, `func_delay.wav`, `func_cadeia.wav`).*

### 3. Java — Paradigma Orientado a Objetos
```bash
javac -d codigo/java_oo/bin codigo/java_oo/*.java
java -cp codigo/java_oo/bin java_oo.Main
```
*Saídas geradas em `audios/oo/` (`oo_ganho.wav`, `oo_fade.wav`, `oo_delay.wav`, `oo_filtro.wav`, `oo_cadeia.wav`).*

### 4. SWI-Prolog — Paradigma Lógico
```bash
swipl -s codigo/prolog_logico/tempo_musical.pl
```
*Consultas de exemplo disponíveis em `codigo/prolog_logico/consultas_e_resultados.md`.*

---

## Benchmark Preliminar — Orientado a Objetos (Java)

Medição obtida sobre `audios/original/audio_original.wav` (`705.600` amostras, `44.100 Hz`, Mono `16-bit`) com **228 LOC** (linhas não vazias em `codigo/java_oo/*.java`):

| Efeito / Operação | Tempo de Execução (ms) | Arquivo Gerado |
| :--- | :---: | :--- |
| **Ganho (-6,0 dB)** | `23,245 ms` | `audios/oo/oo_ganho.wav` |
| **Fade In/Out (2,0 s)** | `9,962 ms` | `audios/oo/oo_fade.wav` |
| **Delay (500 ms, -6,0 dB, 3 ecos)** | `107,581 ms` | `audios/oo/oo_delay.wav` |
| **Filtro Passa-Baixas RC (1000 Hz)** | `37,323 ms` | `audios/oo/oo_filtro.wav` |
| **Rack de Efeitos (Cadeia Completa)** | `186,355 ms` | `audios/oo/oo_cadeia.wav` |