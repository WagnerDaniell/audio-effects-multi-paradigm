# Registro de Consultas e Resultados — Paradigma Lógico (`tempo_musical.pl`)

Arquivo de referência com as consultas formais executadas sobre a base de conhecimento [`tempo_musical.pl`](./tempo_musical.pl) (compatível com **SWI-Prolog** local e **SWISH Online** em https://swish.swi-prolog.org).

---

## 1. Conversão de BPM para Segundos e Milissegundos
```prolog
?- bpm_para_segundos(120, Segundos), bpm_para_ms(120, Milissegundos).
```
**Resultado unificado:**
```text
Segundos = 0.5,
Milissegundos = 500.0.
```

---

## 2. Verificação Lógica de Encaixe do Loop no Compasso (`4/4`)

### Caso Positivo — Áudio Oficial do Projeto (`16,0 s` em `120 BPM`)
```prolog
?- loop_cabe_no_compasso(16.0, 120, quaternario_simples, NumeroCompassos).
```
**Resultado unificado:**
```text
NumeroCompassos = 8.
```
*(Comprova que os `16,0 s` do `audio_original.wav` correspondem a exatos `8` compassos quaternários simples de `2,0 s` cada).*

### Caso Negativo — Teste de Corte Incompleto (`15,0 s` em `120 BPM`)
```prolog
?- loop_cabe_no_compasso(15.0, 120, quaternario_simples, NumeroCompassos).
```
**Resultado unificado:**
```text
false.
```
*(Pois `15,0 / 2,0 = 7,5` compassos, falhando na restrição de compasso inteiro).*

---

## 3. Cálculo de Delays Sincronizados ao BPM por *Backtracking* (`44.100 Hz`)
```prolog
?- delay_sincronizado(120, Figura, 44100, DelayMs, DelaySeg, AmostrasPCM).
```
**Soluções enumeradas por *backtracking*:**

| `Figura` | `DelayMs` | `DelaySeg` | `AmostrasPCM` (`@ 44.100 Hz`) | Uso no Projeto |
| :--- | :---: | :---: | :---: | :--- |
| `semibreve` | `2000.0` | `2.000` | `88200` | Duração exata das rampas de *Fade In/Out* (1 compasso) |
| `minima` | `1000.0` | `1.000` | `44100` | 1/2 compasso |
| **`seminima`** | **`500.0`** | **`0.500`** | **`22050`** | **Parâmetro oficial do efeito *Delay* nos 3 paradigmas e Audacity** |
| `colcheia_pontuada` | `375.0` | `0.375` | `16538` | Delay rítmico pontuado (*dotted eighth*) |
| `colcheia` | `250.0` | `0.250` | `11025` | Subdivisão de 1/2 batida |
| `semicolcheia` | `125.0` | `0.125` | `5513` | Subdivisão rápida de 1/4 de batida |
