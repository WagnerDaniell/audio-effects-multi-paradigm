# Dados de Comparação entre Paradigmas

Esta pasta reúne as métricas de **tempo de execução** e de **linhas de código (LOC)** usadas no paper para comparar os paradigmas Imperativo (Python), Funcional (Python), Orientado a Objetos (Java) e Lógico (Prolog).

## Arquivos

| Arquivo | Gerado por | Conteúdo |
| :--- | :--- | :--- |
| `medir_paradigmas.py` | — | Script de comparação (mede, consolida e gera as tabelas) |
| `comparacao_paradigmas.md` | `medir_paradigmas.py` | Tabelas prontas para o paper: tempos, LOC, ambiente, metodologia e equivalência numérica |
| `comparacao_paradigmas.csv` | `medir_paradigmas.py` | Tempos em formato longo (*tidy*): uma linha por paradigma × efeito |
| `comparacao_loc.csv` | `medir_paradigmas.py` | LOC efetivas por paradigma |
| `imperativo_metricas.json` | `codigo/python_imperativo/efeitos_imperativo.py` | Métricas avulsas do Imperativo (não é sobrescrito pelo script de comparação) |
| `funcional_metricas.json` | `codigo/python_funcional/efeitos_funcional.py` | Métricas avulsas do Funcional (não é sobrescrito pelo script de comparação) |
| `oo_metricas.json` | Módulo Java (`codigo/java_oo/`) | **Contrato de integração do Java** — ver seção abaixo |

> Os números oficiais do paper são os de `comparacao_paradigmas.md`/`.csv`: neles Imperativo e Funcional são medidos **juntos, no mesmo processo**, o que torna a comparação mais justa do que confrontar os JSONs avulsos (gerados em execuções separadas).

## Como Executar

Na raiz do repositório:

```bash
py -3.12 dados_comparacao/medir_paradigmas.py              # 15 rodadas por efeito (padrão)
py -3.12 dados_comparacao/medir_paradigmas.py --rodadas 30  # mais rodadas
```

A execução completa leva cerca de 1 minuto. Se `oo_metricas.json` ainda não existir, o script **não falha**: imprime um aviso e marca a coluna do Java como `pendente`.

## Metodologia de Medição (Python)

1. **Mesmas condições:** Imperativo e Funcional são importados no mesmo processo (`importlib`), usam o mesmo interpretador e recebem o mesmo vetor de amostras de `audios/original/audio_original.wav` (705.600 amostras, 44,1 kHz).
2. **Parâmetros oficiais:** todos os efeitos usam os valores de [`PARAMETROS.md`](../PARAMETROS.md) (Ganho `-6 dB`, Fade `2 s`, Delay `500 ms / -6 dB / 3 ecos`, Normalização `-1 dBFS`, Cadeia `Ganho -> Delay -> Fade`).
3. **Aquecimento:** 1 execução não cronometrada por paradigma e efeito. As saídas do aquecimento são comparadas amostra a amostra (seção 5 do `.md`) para comprovar que os dois paradigmas fazem exatamente o mesmo processamento.
4. **Rodadas intercaladas:** em cada rodada os paradigmas se alternam (Imp → Func, depois Func → Imp, ...), neutralizando vieses de ordem (cache, *turbo boost*, aquecimento térmico).
5. **Cronômetro:** `time.perf_counter()` envolvendo **apenas** a chamada do efeito.
6. **Coletor de lixo:** `gc.collect()` antes de cada rodada e `gc.disable()` durante a região cronometrada, para que uma coleta cíclica disparada ao acaso não penalize um paradigma. A contagem de referências do CPython continua ativa (liberar tuplas intermediárias faz parte do custo real do Funcional). O resultado de cada rodada é liberado **fora** da região medida.
7. **O que entra no tempo de cada paradigma:**
   - **Imperativo:** a cópia do buffer (`list(original)`) é feita **fora** da região medida, pois os procedimentos alteram o buffer no lugar e precisam de um buffer "limpo" a cada rodada (mesmo critério do próprio módulo imperativo).
   - **Funcional:** a mesma tupla imutável é passada em todas as rodadas (não há o que copiar). A **alocação da nova tupla de saída** — e, na cadeia, das tuplas intermediárias criadas pela composição — é **inerente ao paradigma** e, por isso, faz parte do tempo medido. Essa é uma diferença de custo real entre os paradigmas, não um viés da medição.
8. **Estatísticas:** média, desvio padrão amostral (`statistics.stdev`, divisor `n - 1`), mínimo e máximo, em milissegundos.
9. **Efeitos exclusivos:** Normalização existe só no Funcional e Filtro passa-baixas só no OO (Java); nas tabelas os demais paradigmas aparecem com `—`.

## Contagem de LOC

**LOC efetivas** = linhas físicas excluindo linhas em branco e comentários:

| Linguagem | Arquivos contados | Excluído da contagem |
| :--- | :--- | :--- |
| Python | o módulo `.py` de cada paradigma | linhas em branco, comentários `#` e docstrings `"""..."""` / `'''...'''` (mesma regra de `contar_loc_efetivas` do Imperativo) |
| Java | todos os `.java` em `codigo/java_oo/` (recursivo) | linhas em branco, linhas iniciadas por `//` e linhas dentro de blocos `/* ... */` / Javadoc `/** ... */` |
| Prolog *(informativo)* | `codigo/prolog_logico/tempo_musical.pl` | linhas em branco, linhas iniciadas por `%` e linhas dentro de blocos `/* ... */` |

Conta-se o **módulo completo** (efeitos + leitura/escrita de WAV + medição de tempo). Para o Java, a contagem automática dos `.java` tem prioridade; o campo `loc_modulo_completo` do `oo_metricas.json` só é usado se não houver nenhum `.java` no repositório. O Prolog não processa áudio (apenas regras de tempo musical), por isso aparece só na tabela de LOC.

## Contrato do Módulo Java: `dados_comparacao/oo_metricas.json`

O módulo Orientado a Objetos (issue #3) deve gravar suas métricas em **`dados_comparacao/oo_metricas.json`**, no **mesmo esquema** de `imperativo_metricas.json`. O script de comparação lê esse arquivo e preenche a coluna *Orientado a Objetos (Java)* automaticamente.

### Esquema

| Campo | Tipo | Obrigatório | Descrição |
| :--- | :--- | :---: | :--- |
| `paradigma` | string | sim | Descrição curta, ex.: `"Orientado a Objetos (Java 21 - interface Efeito e Rack)"` |
| `loc_modulo_completo` | inteiro | sim | LOC efetivas de todos os `.java` do módulo, **excluindo linhas em branco e comentários** (`//`, `/* */`, `/** */`) |
| `amostras_processadas` | inteiro | sim | Deve ser `705600` (16 s × 44.100 Hz) |
| `sample_rate_hz` | inteiro | sim | Deve ser `44100` |
| `tempos_execucao` | objeto | sim | Um objeto por efeito, com as chaves abaixo |
| `ambiente` | objeto | não | Informações livres do runtime (ex.: `java_version`, `jvm`, `aquecimentos`); documentação para o paper (não são exibidas na tabela) |

Chaves de `tempos_execucao` (exatamente estes nomes): `ganho`, `fade`, `delay`, `filtro`, `cadeia_completa`. Cada uma contém:

| Campo | Tipo | Descrição |
| :--- | :--- | :--- |
| `media_ms` | número | Média das rodadas, em **milissegundos** |
| `desvio_padrao_ms` | número | Desvio padrão **amostral** (divisor `n - 1`), em ms |
| `min_ms` | número | Menor tempo observado, em ms |
| `max_ms` | número | Maior tempo observado, em ms |
| `rodadas` | inteiro | Número de rodadas cronometradas (use `15`, o mesmo padrão do Python) |

Use ponto como separador decimal (JSON padrão) e arredonde para 3 casas. O arquivo deve ser UTF-8.

### Exemplo

```json
{
  "paradigma": "Orientado a Objetos (Java 21 - interface Efeito e Rack)",
  "loc_modulo_completo": 210,
  "amostras_processadas": 705600,
  "sample_rate_hz": 44100,
  "ambiente": {
    "java_version": "21.0.2",
    "jvm": "OpenJDK 64-Bit Server VM",
    "aquecimentos": 1
  },
  "tempos_execucao": {
    "ganho":           { "media_ms": 3.104,  "desvio_padrao_ms": 0.212, "min_ms": 2.901,  "max_ms": 3.517,  "rodadas": 15 },
    "fade":            { "media_ms": 2.011,  "desvio_padrao_ms": 0.104, "min_ms": 1.903,  "max_ms": 2.230,  "rodadas": 15 },
    "delay":           { "media_ms": 5.532,  "desvio_padrao_ms": 0.301, "min_ms": 5.120,  "max_ms": 6.044,  "rodadas": 15 },
    "filtro":          { "media_ms": 4.018,  "desvio_padrao_ms": 0.198, "min_ms": 3.811,  "max_ms": 4.402,  "rodadas": 15 },
    "cadeia_completa": { "media_ms": 11.020, "desvio_padrao_ms": 0.497, "min_ms": 10.415, "max_ms": 12.003, "rodadas": 15 }
  }
}
```

*(Valores meramente ilustrativos.)*

### Como medir no Java (para manter a comparação justa)

- Mesma entrada: `audios/original/audio_original.wav`, convertida para `double` em `[-1.0, 1.0]` dividindo por `32768.0`.
- Mesmos parâmetros de [`PARAMETROS.md`](../PARAMETROS.md); a cadeia é `Ganho -> Delay -> Fade` (o filtro não entra na cadeia).
- 1 execução de aquecimento por efeito (não cronometrada) e `15` rodadas cronometradas; registre em `ambiente.aquecimentos` se usar mais aquecimentos por causa do JIT.
- Cronometre com `System.nanoTime()` **apenas** a chamada do efeito; se o efeito altera o array no lugar, faça a cópia (`original.clone()`) **antes** de iniciar o cronômetro — o mesmo critério do Imperativo. Se o efeito devolve um novo array, a alocação faz parte do tempo (mesmo critério do Funcional).
- Calcule média, desvio padrão amostral (`n - 1`), mínimo e máximo, convertendo nanossegundos para milissegundos (`/ 1_000_000.0`).

Esboço:

```java
double[] tempos = new double[rodadas];
efeito.aplicar(original.clone());                 // aquecimento
for (int r = 0; r < rodadas; r++) {
    double[] buffer = original.clone();           // fora da região medida
    long t0 = System.nanoTime();
    efeito.aplicar(buffer);
    long t1 = System.nanoTime();
    tempos[r] = (t1 - t0) / 1_000_000.0;
}
```

> Os tempos do Java são medidos em outro processo (JVM com compilação JIT), não no mesmo processo do Python. O `.md` gerado registra essa ressalva, que deve ser considerada na discussão do paper.

## Formato do CSV de Tempos

`comparacao_paradigmas.csv` usa ponto como separador decimal e as colunas:

```text
paradigma,linguagem,efeito,media_ms,desvio_padrao_ms,min_ms,max_ms,rodadas,status
```

- `status = medido` — medido ao vivo pelo script (Imperativo e Funcional);
- `status = importado_oo_metricas_json` — lido do contrato do Java;
- `status = pendente` — métrica ainda não disponível; as colunas numéricas ficam **vazias**.

Combinações paradigma × efeito que não existem por especificação (ex.: Normalização no Imperativo) simplesmente não aparecem no CSV.
