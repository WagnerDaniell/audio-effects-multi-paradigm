# Paradigma Funcional (Python)

Implementação dos efeitos de áudio digital utilizando **funções puras** e **dados imutáveis**: as amostras trafegam como `tuple`, nenhum efeito altera a entrada e cada transformação devolve uma **nova** tupla, construída com `map`, `reduce` e `compose`.

## Como Executar
Na raiz do repositório:
```bash
python codigo/python_funcional/efeitos_funcional.py
```

## Arquivos Gerados
- `audios/funcional/func_ganho.wav` — Ganho de `-6,0 dB` (`fator ≈ 0.501187`) aplicado com `map`
- `audios/funcional/func_normalizado.wav` — Normalização de pico para `-1,0 dBFS` (`alvo ≈ 0.891251`), com `pico = reduce(max, map(abs, x))` e `escala = alvo / pico`
- `audios/funcional/func_fade.wav` — Fade In linear (`0–2 s`) e Fade Out linear (`14–16 s`), cada amostra calculada como função pura do seu índice
- `audios/funcional/func_delay.wav` — Delay regular sincronizado (`500 ms`, `-6,0 dB`, `3` ecos) como filtro FIR sobre a tupla original imutável (a soma dos ecos de cada amostra é feita com `reduce`)
- `audios/funcional/func_cadeia.wav` — Cadeia por composição: `compose(fade, delay, ganho)(x) == fade(delay(ganho(x)))`
- `dados_comparacao/funcional_metricas.json` — Tempos médios de execução (`ms`) e contagem de LOC, no mesmo esquema de `imperativo_metricas.json` (acrescido de `normalizacao`)

## Técnicas Funcionais Utilizadas
- **Imutabilidade (`tuple`)** — o buffer de áudio é uma tupla; não há `x[i] = ...`, `.append`, atribuições aumentadas em contêineres nem acumuladores mutáveis nos efeitos.
- **`map`** — transforma amostra a amostra (Ganho, Normalização, Fade, Delay e conversão para PCM 16-bit).
- **`functools.reduce`** — encontra o pico na Normalização, soma os ecos de cada amostra no Delay e, até na contagem de LOC, percorre as linhas com um estado imutável `(em_docstring, loc)`.
- **`itertools.accumulate`** — gera os ganhos dos ecos `g, g·g, (g·g)·g` por multiplicação sucessiva.
- **`compose`** — composição matemática da direita para a esquerda, `compose(f, g, h)(x) == f(g(h(x)))`, implementada com `reduce`.
- **Aplicação parcial (`functools.partial`)** — fixa os parâmetros oficiais (`PARAMETROS.md`) e transforma cada efeito em função unária, pronta para ser composta.

## Núcleo Funcional, Casca Imperativa
As funções de efeito (`aplicar_ganho`, `normalizar`, `aplicar_fade`, `aplicar_delay`, `compose` e `aplicar_cadeia`) são **100% puras**: sem laços explícitos, sem estado mutável e sem efeitos colaterais. Já as operações que são intrinsecamente impuras — gravar WAV em disco, ler o relógio para cronometrar e imprimir no console — ficam isoladas no `main()` e nos auxiliares de medição, escritas com laços `for` explícitos. Essa separação deixa claro onde há efeito colateral e evita usar `map` apenas para provocá-lo, reservando `map`/`reduce`/`compose` para as transformações do sinal.

## Fidelidade com o Paradigma Imperativo
A aritmética de ponto flutuante replica exatamente a ordem de operações de `efeitos_imperativo.py` (fator `10^(dB/20)`, envelope `(x * env_in) * env_out`, ganhos dos ecos por multiplicação sucessiva em vez de `g ** k`, mesma ordem de soma e mesmo arredondamento para 16-bit). Por isso `func_ganho.wav`, `func_fade.wav`, `func_delay.wav` e `func_cadeia.wav` são **idênticos byte a byte** a `imp_ganho.wav`, `imp_fade.wav`, `imp_delay.wav` e `imp_cadeia.wav`. A Normalização é exclusiva deste paradigma e não possui equivalente imperativo.
