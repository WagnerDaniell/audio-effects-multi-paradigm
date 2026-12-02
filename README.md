# Processamento de Efeitos de Áudio Digital em Múltiplos Paradigmas

> **Trabalho Integrado:** *Paradigmas da Programação* + *Sistemas Multimídia*  
> **Docente:** Prof. Filipe Araujo  
> **Instituição:** Centro Universitário Maurício de Nassau (UNINASSAU) – Paulista, PE

Repositório oficial contendo os códigos-fonte, arquivos de áudio (`.wav`), métricas experimentais de desempenho e linhas de código (LOC), capturas comparativas de formas de onda frente ao **Audacity** e artigo científico no **Modelo Oficial da SBC**.

---

## Sumário
1. [Visão Geral do Experimento](#1-visão-geral-do-experimento)
2. [Equipe e Divisão de Responsabilidades](#2-equipe-e-divisão-de-responsabilidades)
3. [Metodologia Passo a Passo (Código vs. Audacity)](#3-metodologia-passo-a-passo-código-vs-audacity)
4. [Arquitetura dos 4 Paradigmas Implementados](#4-arquitetura-dos-4-paradigmas-implementados)
5. [Parâmetros Acústicos e Matriz de Arquivos `.wav`](#5-parâmetros-acústicos-e-matriz-de-arquivos-wav)
6. [Resultados Consolidados (Tempo de Execução e LOC)](#6-resultados-consolidados-tempo-de-execução-e-loc)
7. [Estrutura de Diretórios](#7-estrutura-de-diretórios)
8. [Como Executar e Reproduzir](#8-como-executar-e-reproduzir)
9. [Declaração de Uso de Inteligência Artificial e Revisão Humana](#9-declaração-de-uso-de-inteligência-artificial-e-revisão-humana)

---

## 1. Visão Geral do Experimento

Um arquivo de áudio digital não comprimido (`WAV PCM`) representa uma onda sonora como uma sequência discreta de amplitudes no tempo (neste projeto, `44.100` amostras por segundo). Sob essa perspectiva, efeitos sonoros como **Ganho**, **Fade In/Out**, **Delay**, **Normalização** e **Filtro Passa-Baixas** constituem transformações matemáticas aplicadas sobre esse vetor numérico.

O objetivo deste projeto é implementar exatamente as **mesmas transformações de sinal** sob **quatro paradigmas de programação distintos** (**Imperativo**, **Funcional**, **Orientado a Objetos** e **Lógico**), avaliando:
1. ** Em Sistemas Multimídia:** A fidelidade acústica e visual das formas de onda geradas via código quando confrontadas lado a lado com o processamento de referência realizado no **Audacity** sob parâmetros idênticos (`dB`, `ms`, `s`, `BPM`, `Hz`).
2. ** Em Paradigmas da Programação:** Os *trade-offs* estruturais entre estado mutável *in-place*, imutabilidade com funções puras de ordem superior, polimorfismo orientado a objetos e inferência declarativa em lógica de primeira ordem, quantificados por **tempo de execução**, **linhas de código efetivas (LOC)** e **legibilidade**.

---

## 2. Equipe e Divisão de Responsabilidades

| Integrante | Matrícula | GitHub | E-mail | Frente Principal no Projeto |
| :--- | :---: | :---: | :--- | :--- |
| **Wagner Daniel Malta Rodrigues** | `01709352` | [`@WagnerDaniell`](https://github.com/WagnerDaniell) | `wagnerdaniell06@gmail.com` | Síntese do áudio base (`120 BPM`), **Paradigma Imperativo (Python)**, **Paradigma Lógico (Prolog)** e consolidação dos benchmarks |
| **Sidney Cirino de Souza Filho** | `01153674` | [`@SidneyCirinoSF`](https://github.com/SidneyCirinoSF) | `sidneycirinosf@gmail.com` | **Paradigma Funcional (Python)** e arquitetura do script estatístico de comparação (`medir_paradigmas.py`) |
| **Pedro Henrique Vasconcellos Valença** | `01705254` | [`@PedroValencav2`](https://github.com/PedroValencav2) | `pedrovalenca3@gmail.com` | **Paradigma Orientado a Objetos (Java — `RackDeEfeitos`)** e documentação técnica |
| **Fabricio Batista de Araújo** | `01706468` | [`@Cibr0`](https://github.com/Cibr0) | `fabriciobatista2005@gmail.com` | Processamento de referência no **Audacity**, capturas comparativas das formas de onda e pacote de mídia (`.zip`) |
| **Joalison Joaquim da Silva** | `01704791` | [`@Joalison7`](https://github.com/Joalison7) | `joalisonalison970@gmail.com` | Redação científica, diagramação e revisão do artigo no **Modelo Oficial da SBC** (`4 a 6 páginas`) |

---

## 3. Metodologia Passo a Passo (Código vs. Audacity)

1. **Áudio Base Padronizado (`audios/original/audio_original.wav`):** Faixa musical sintetizada com exatos **`16,00 s`**, **Mono**, **`44.100 Hz`**, **`16-bit PCM`** (`705.600` amostras) em **`120 BPM`** (`8` compassos `4/4` na progressão `Am – F – C – G`). O pico foi calibrado em `-6,02 dBFS` (`0.50`) para eliminar qualquer risco de *clipping* nos ecos do *Delay*, incluindo uma pausa rítmica entre `6,0 s` e `8,0 s` para evidenciar visualmente as repetições na forma de onda.
2. **Processamento via Código:** Cada paradigma lê o mesmo `audio_original.wav`, aplica os efeitos isolados e a cadeia completa (`Ganho → Delay → Fade`) seguindo as equações de [`PARAMETROS.md`](./PARAMETROS.md) e exporta os respectivos arquivos `.wav`.
3. **Processamento de Referência no Audacity:** O mesmo `audio_original.wav` é submetido às ferramentas nativas do **Audacity** (*Amplify*, *Fade In/Out*, *Delay*, *Normalize* e *Low-Pass Filter*) com idêntica parametrização, exportando os gabaritos em `audios/audacity/`.
4. **Comparação Cruzada:** As saídas dos códigos e do Audacity são inspecionadas lado a lado em `prints_ondas/` (mesma escala vertical e temporal), enquanto o script `dados_comparacao/medir_paradigmas.py` verifica a equivalência numérica amostra a amostra e coleta estatísticas de tempo (`15` rodadas) e LOC.

---

## 4. Arquitetura dos 4 Paradigmas Implementados

| Paradigma | Linguagem | Diretório | Decisões Arquiteturais e Características Idiomáticas |
| :--- | :---: | :--- | :--- |
| **Imperativo** | Python 3.12 | [`codigo/python_imperativo/`](./codigo/python_imperativo/) | Estado mutável explícito e controle por índices (`for i in range(...)`). Todos os procedimentos retornam `None` e alteram o buffer **no lugar (*in-place*)** com `O(1)` de memória auxiliar (no *Delay* FIR de 3 ecos, percorre o vetor em ordem reversa `n-1 → 0` para não sobrescrever amostras passadas antes da leitura). |
| **Funcional** | Python 3.12 | [`codigo/python_funcional/`](./codigo/python_funcional/) | Imutabilidade estrita sobre tuplas (`tuple[float, ...]`) e funções 100% puras sem laços `for` no núcleo DSP: `map` no *Ganho*, `reduce(max, map(abs, x))` para localizar o pico e *Normalizar*, `reduce` + `itertools.accumulate` nos ecos do *Delay*, e composição de alta ordem `compose(fade, delay, ganho)` com `functools.partial`. |
| **Orientado a Objetos** | Java 21 | [`codigo/java_oo/`](./codigo/java_oo/) | Abstração e polimorfismo por meio da interface `Efeito`, encapsulamento dos parâmetros acústicos nas classes concretas `Ganho`, `Fade`, `Delay` e `Filtro` (passa-baixas RC de 1ª ordem), e composição sequencial via padrão *Composite* na classe `RackDeEfeitos`. |
| **Lógico** | SWI-Prolog | [`codigo/prolog_logico/`](./codigo/prolog_logico/) | Base declarativa de fatos rítmicos (`compasso/3`, `figura_ritmica/2`) e regras de unificação lógica: converte `120 BPM → 0,5 s` (`bpm_para_segundos/2`), comprova que `16,0 s` fecham exatos `8` compassos `4/4` (`loop_cabe_no_compasso/4`) e deduz por *backtracking* o atraso exato de `500,0 ms` / `22.050` amostras (`delay_sincronizado/6`). |

---

## 5. Parâmetros Acústicos e Matriz de Arquivos `.wav`

Todos os detalhes matemáticos encontram-se documentados em [`PARAMETROS.md`](./PARAMETROS.md):

| Efeito | Parâmetro em Código | Configuração Equivalente no Audacity | Imperativo | Funcional | OO (Java) | Audacity |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| **Ganho** | `-6,0 dB` (`× 0.501187`) | *Amplify*: `-6.0 dB` | `imp_ganho.wav` | `func_ganho.wav` | `oo_ganho.wav` | `aud_ganho.wav` |
| **Fade In / Out** | Linear `0–2 s` e `14–16 s` | *Fade In* (`0–2s`) + *Fade Out* (`14–16s`) | `imp_fade.wav` | `func_fade.wav` | `oo_fade.wav` | `aud_fade.wav` |
| **Delay** | `500 ms` (`120 BPM`), `-6 dB`, `3` ecos | *Delay*: `Regular`, `-6.0 dB`, `0.500 s`, `3` ecos | `imp_delay.wav` | `func_delay.wav` | `oo_delay.wav` | `aud_delay.wav` |
| **Normalização** | Pico alvo `-1,0 dBFS` (`0.89125`) | *Normalize*: Peak to `-1.0 dB` | — | `func_normalizado.wav` | — | `aud_normalizado.wav` |
| **Filtro RC** | Passa-baixas `fc = 1.000 Hz` | *Low-Pass Filter*: `1000 Hz`, `6 dB/octave` | — | — | `oo_filtro.wav` | `aud_filtro.wav` |
| **Cadeia** | `Ganho → Delay → Fade` | Sequência `Amplify → Delay → Fade In/Out` | `imp_cadeia.wav` | `func_cadeia.wav` | `oo_cadeia.wav` | `aud_cadeia.wav` |

---

## 6. Resultados Consolidados (Tempo de Execução e LOC)

Medições obtidas em bancada única (**AMD Ryzen 5 4600G**, 16 GB RAM, Windows 11 64-bit, **CPython 3.12.10** e **OpenJDK 21.0.13** com aquecimento JIT + `15` rodadas cronometradas sobre `705.600` amostras). Relatório completo disponível em [`dados_comparacao/comparacao_paradigmas.md`](./dados_comparacao/comparacao_paradigmas.md):

| Efeito Avaliado | Imperativo (Python) | Funcional (Python) | Orientado a Objetos (Java) | Razão Funcional / Imperativo |
| :--- | ---: | ---: | ---: | ---: |
| **Ganho (-6 dB)** | `43,99 ± 0,92 ms` | `209,46 ± 1,69 ms` | `1,22 ± 0,10 ms` | `4,76×` |
| **Fade In/Out (2 s)** | `21,36 ± 0,25 ms` | `140,68 ± 2,33 ms` | `0,78 ± 0,04 ms` | `6,59×` |
| **Delay (500 ms, 3 ecos)** | `306,98 ± 2,29 ms` | `679,87 ± 5,21 ms` | `23,98 ± 0,19 ms` | `2,21×` |
| **Normalização (-1 dBFS)** | — | `107,06 ± 0,79 ms` | — | — |
| **Filtro Passa-Baixas (1 kHz)** | — | — | `2,33 ± 0,04 ms` | — |
| **Cadeia Completa** | `371,69 ± 12,35 ms` | `1041,59 ± 9,11 ms` | `28,49 ± 0,59 ms` | `2,80×` |

* **Contagem automática de LOC efetivas** *(excluindo linhas em branco, comentários e docstrings)*:
  * **Funcional (Python):** `156 LOC` *(mais conciso entre os módulos DSP)*
  * **Imperativo (Python):** `171 LOC`
  * **Orientado a Objetos (Java):** `339 LOC` *(distribuídas em 8 arquivos `.java`)*
  * **Lógico (SWI-Prolog):** `62 LOC` *(regras declarativas de tempo musical)*
* **Equivalência numérica:** Diferença máxima absoluta de **`0.000e+00` (idênticos bit a bit)** entre os arquivos `.wav` gerados pelos paradigmas em Python e Java para Ganho, Fade, Delay e Cadeia.

---

## 7. Estrutura de Diretórios

```text
audio-effects-multi-paradigm/
├── PARAMETROS.md                  # Especificação formal das fórmulas DSP e parâmetros do Audacity
├── README.md                      # Documentação geral, instruções de execução e declaração de IA
├── audios/
│   ├── original/                  # audio_original.wav (16,0 s, Mono, 44.100 Hz, 16-bit, 120 BPM)
│   ├── imperativo/                # WAVs gerados pelo Python Imperativo (imp_*.wav)
│   ├── funcional/                 # WAVs gerados pelo Python Funcional (func_*.wav)
│   ├── oo/                        # WAVs gerados pelo Java Orientado a Objetos (oo_*.wav)
│   └── audacity/                  # WAVs de referência exportados pelo Audacity (aud_*.wav)
├── codigo/
│   ├── gerar_audio_original.py    # Sintetizador determinístico da faixa musical base
│   ├── python_imperativo/         # Implementação Imperativa (laços for e mutação in-place)
│   ├── python_funcional/          # Implementação Funcional (map, reduce, accumulate e compose)
│   ├── java_oo/                   # Implementação OO (Efeito, Ganho, Fade, Delay, Filtro, RackDeEfeitos)
│   └── prolog_logico/             # Implementação Lógica (tempo_musical.pl e consultas)
├── dados_comparacao/              # medir_paradigmas.py + JSONs, CSVs e tabelas consolidadas
├── prints_ondas/                  # Capturas lado a lado das formas de onda (Código vs. Audacity)
└── paper/                         # Artigo científico final no Modelo Oficial da SBC (PDF/DOCX)
```

---

## 8. Como Executar e Reproduzir

### Pré-requisitos
* **Python 3.10+** (apenas biblioteca padrão — zero pacotes externos necessários)
* **Java JDK 17+** (`javac` e `java`, utilizando apenas `javax.sound.sampled` nativo)
* **SWI-Prolog 9.0+** (`swipl` local ou via navegador em https://swish.swi-prolog.org)

Todos os comandos abaixo devem ser executados **a partir da raiz do repositório**:

```bash
# 0. (Opcional) Regerar o áudio base de 16s em 120 BPM
python codigo/gerar_audio_original.py

# 1. Executar o Paradigma Imperativo (Python) -> gera audios/imperativo/*.wav
python codigo/python_imperativo/efeitos_imperativo.py

# 2. Executar o Paradigma Funcional (Python) -> gera audios/funcional/*.wav
python codigo/python_funcional/efeitos_funcional.py

# 3. Compilar e executar o Paradigma Orientado a Objetos (Java) -> gera audios/oo/*.wav e oo_metricas.json
javac -encoding UTF-8 -d codigo/java_oo/bin codigo/java_oo/*.java
java -cp codigo/java_oo/bin java_oo.Main

# 4. Executar a suíte de validação do Paradigma Lógico (SWI-Prolog)
swipl -q -s codigo/prolog_logico/tempo_musical.pl -g executar_validacao_projeto -t halt

# 5. Consolidar todos os benchmarks de tempo e contagem de LOC em dados_comparacao/
python dados_comparacao/medir_paradigmas.py --rodadas 15
```

---

## 9. Declaração de Uso de Inteligência Artificial e Revisão Humana

Em estrito cumprimento às diretrizes de integridade acadêmica estabelecidas para este trabalho integrado (*"IA permitida se declarada; sem declaração e revisão, nota zero"*), a equipe declara de forma transparente onde ferramentas de Inteligência Artificial Generativa (assistentes baseados em LLMs, como Google Gemini / Claude) foram empregadas como suporte técnico e como cada artefato foi revisado e validado pelos integrantes:

### Onde a IA foi utilizada como apoio:
1. **Organização do Repositório e Documentação:** Apoio na estruturação da árvore de pastas, formatação de tabelas em Markdown (`README.md` e `PARAMETROS.md`) e divisão de tarefas (*GitHub Issues*) entre os cinco integrantes.
2. **Síntese do Sinal de Teste e Apoio de Codificação:** Auxílio na escrita do gerador matemático do sinal de referência (`codigo/gerar_audio_original.py`), estruturação de rotinas de leitura/escrita binária de cabeçalhos `WAV PCM 16-bit`, refatoração idiomática de construções específicas de cada paradigma (como iteração reversa *in-place* no Imperativo, composição funcional em tuplas imutáveis, serialização de métricas em Java e sintaxe de formatação de saída em SWI-Prolog) e automação do script de *benchmarking* (`dados_comparacao/medir_paradigmas.py`).
3. **Apoio Redacional no Artigo:** Suporte na revisão gramatical, coesão textual e adequação estética às normas de formatação do modelo da Sociedade Brasileira de Computação (SBC).

### Revisão Humana, Auditoria Técnica e Responsabilidade Autoral:
Todo conteúdo gerado com assistência computacional passou por **revisão crítica, execução prática e validação integral pelos membros da equipe**, compreendendo:
* **Revisão de código e aderência aos paradigmas:** Inspeção manual de todos os módulos (`.py`, `.java` e `.pl`) via *Pull Requests* no GitHub para assegurar que cada implementação respeita rigorosamente as restrições teóricas do seu paradigma;
* **Auditoria numérica e acústica dos arquivos `.wav`:** Execução real em máquina controlada, conferência de cabeçalhos PCM (`44.100 Hz`, Mono, `16-bit`), verificação matemática dos picos em `dBFS` (ausência total de *clipping*) e comprovação de identidade binária (`0.000e+00` de erro) entre as saídas dos diferentes paradigmas;
* **Validação manual no Audacity:** Aplicação manual de todos os efeitos no software **Audacity**, audição crítica das faixas resultantes e captura comparativa das formas de onda;
* **Verificação bibliográfica e científica:** Checagem individual da existência real e exatidão de todas as referências citadas no artigo, sendo os autores humanos integralmente responsáveis pela correção técnica e científica da entrega.
