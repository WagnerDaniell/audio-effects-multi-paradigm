# Paradigma Lógico (SWI-Prolog)

Base de conhecimento e regras declarativas em Prolog (`tempo_musical.pl`) para modelagem matemática do tempo musical e cálculo dos parâmetros temporais sincronizados usados nos demais paradigmas.

## Predicados Implementados
1. **Conversão de BPM para tempo:**
   - `bpm_para_segundos(BPM, SegundosPorBatida)`
   - `bpm_para_ms(BPM, MsPorBatida)`
2. **Verificação lógica de encaixe no compasso:**
   - `duracao_compasso(BPM, NomeCompasso, SegundosCompasso)`
   - `loop_cabe_no_compasso(DuracaoLoopSeg, BPM, NomeCompasso, NumeroCompassos)`
3. **Cálculo de Delay sincronizado ao BPM (com suporte a *backtracking*):**
   - `delay_sincronizado(BPM, Figura, SampleRateHz, DelayMs, DelaySeg, AmostrasPCM)`

## Como Executar

### 1. Suíte automatizada de validação do projeto
```bash
swipl -q -s codigo/prolog_logico/tempo_musical.pl -g executar_validacao_projeto -t halt
```

### 2. Consultas interativas no interpretador (`swipl codigo/prolog_logico/tempo_musical.pl`)
```prolog
?- bpm_para_segundos(120, Segundos).
% Segundos = 0.5.

?- loop_cabe_no_compasso(16.0, 120, quaternario_simples, Compassos).
% Compassos = 8.

?- loop_cabe_no_compasso(15.0, 120, quaternario_simples, Compassos).
% false.

?- delay_sincronizado(120, seminima, 44100, DelayMs, DelaySeg, Amostras).
% DelayMs = 500.0, DelaySeg = 0.5, Amostras = 22050.
```
