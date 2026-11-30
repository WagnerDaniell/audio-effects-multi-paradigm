# Parâmetros Oficiais Padronizados do Projeto

> **ATENÇÃO EQUIPE:** Todos os paradigmas (**Imperativo**, **Funcional**, **Orientado a Objetos** e **Lógico**) e os testes de referência no **Audacity** DEVEM utilizar rigorosamente o mesmo áudio original e os mesmos parâmetros abaixo para garantir fidelidade nas formas de onda (3,0 pts em Sistemas Multimídia) e justiça nos benchmarks (2,0 pts em Paradigmas).

---

## 1. Especificação do Áudio Original (`audios/original/audio_original.wav`)
- **Duração exata:** `16,0 segundos` *(dentro da faixa exigida de 10 a 30 s)*
- **Formato:** `WAV` (RIFF PCM não comprimido)
- **Canais:** `Mono` (1 canal)
- **Taxa de amostragem (*Sample Rate*):** `44.100 Hz` (`705.600` amostras totais)
- **Resolução (*Bit Depth*):** `16-bit PCM` (inteiros com sinal em `[-32768, 32767]`, normalizados em ponto flutuante para `[-1.0, 1.0]`)
- **Andamento e Compasso:** `120 BPM`, compasso quaternário simples `4/4`
  - `1 batida (semínima)` = `60 / 120` = **`0,5 s` (`500 ms` = `22.050` amostras)**
  - `1 compasso (4 batidas)` = **`2,0 s`** → `16,0 s` correspondem a **exatos `8` compassos inteiros**

---

## 2. Parâmetros Exatos dos Efeitos

| Efeito | Parâmetro em Código | Configuração Equivalente no Audacity | Fórmula / Comportamento Esperado |
| :--- | :--- | :--- | :--- |
| **1. Ganho** | **`-6,0 dB`** (`fator = 10^(-6/20) ≈ 0.50118723`) | *Effect → Volume and Compression → Amplify*: **`-6.0 dB`** | `y[n] = x[n] * 10^(-6.0 / 20.0)` |
| **2. Fade In / Out** | **Fade In:** `0,0 s` a `2,0 s` (`88.200` amostras)<br>**Fade Out:** `14,0 s` a `16,0 s` (`88.200` amostras) | Selecionar `0–2 s` → *Fading → Fade In*;<br>Selecionar `14–16 s` → *Fading → Fade Out* | Envelope linear de `0.0 -> 1.0` nas primeiras `88.200` amostras e `1.0 -> 0.0` nas últimas `88.200` amostras |
| **3. Delay** | **Atraso:** `500 ms` (`22.050` amostras)<br>**Decaimento:** `-6,0 dB` por eco (`≈ 0.501187`)<br>**Ecos:** `3` repetições (*Regular*) | *Effect → Delay and Reverb → Delay*:<br>Type: `Regular`, Delay level: `-6.0 dB`, Delay time: `0.500 s`, Pitch: `0`, Number of echoes: `3`, Allow duration to change: `No` *(manter 16,0 s)* | `y[n] = x[n] + sum_{k=1..3} (g^k * x[n - k*D])`, onde `D = 22050` e `g = 10^(-6/20)` (com *clamp* em `[-1.0, 1.0]`) |
| **4. Normalização** *(Funcional)* | **Pico alvo:** `-1,0 dBFS` (`alvo = 10^(-1/20) ≈ 0.891251`) | *Effect → Volume and Compression → Normalize*:<br>Normalize peak amplitude to **`-1.0 dB`** (sem remover DC offset ou mantendo sinal centrado em zero) | `pico = reduce(max, map(abs, x))` → `escala = alvo / pico` |
| **5. Filtro Passa-Baixas** *(OO Java)* | **Frequência de corte (`fc`):** `1.000 Hz` (RC de 1ª ordem, `6 dB/oitava`) | *Effect → EQ and Filters → Low-Pass Filter*:<br>Frequency: `1000 Hz`, Roll-off: **`6 dB per octave`** | `RC = 1 / (2 * pi * fc)`, `dt = 1 / 44100`, `alpha = dt / (RC + dt)`, `y[n] = y[n-1] + alpha * (x[n] - y[n-1])` |
| **6. Cadeia Completa** | Ordem: **`Ganho (-6 dB) -> Delay (500 ms) -> Fade In/Out (2 s)`** | Aplicar na sequência: `Amplify (-6 dB)` → `Delay (0.5 s, -6 dB, 3 ecos)` → `Fade In (0–2s)` & `Fade Out (14–16s)` | No Funcional `compose(f, g, h)(x)` lembre-se da ordem matemática: `fade(delay(ganho(x)))`! |

---

## 3. Padrão de Nomes dos Arquivos `.wav` Gerados

- `audios/original/audio_original.wav`
- `audios/imperativo/` → `imp_ganho.wav`, `imp_fade.wav`, `imp_delay.wav`, `imp_cadeia.wav`
- `audios/funcional/` → `func_ganho.wav`, `func_normalizado.wav`, `func_fade.wav`, `func_delay.wav`, `func_cadeia.wav`
- `audios/oo/` → `oo_ganho.wav`, `oo_fade.wav`, `oo_delay.wav`, `oo_filtro.wav`, `oo_cadeia.wav`
- `audios/audacity/` → `aud_ganho.wav`, `aud_normalizado.wav`, `aud_fade.wav`, `aud_delay.wav`, `aud_filtro.wav`, `aud_cadeia.wav`
