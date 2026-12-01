% ============================================================================
% Paradigma Lógico (SWI-Prolog) — Regras Declarativas de Tempo Musical e Áudio
% Disciplinas: Paradigmas da Programação + Sistemas Multimídia (UNINASSAU)
%
% Objetivos atendidos:
% 1. Converter BPM em segundos e milissegundos por batida;
% 2. Verificar se a duração de um loop de áudio cabe exatamente no compasso;
% 3. Calcular tempos de Delay sincronizados ao BPM (em ms e amostras PCM).
% ============================================================================

% --- Base de Fatos: Fórmulas de Compasso (Nome, Numerador, Denominador) ---
compasso(quaternario_simples, 4, 4).
compasso(ternario_simples,    3, 4).
compasso(binario_simples,     2, 4).
compasso(sextenario_composto, 6, 8).

% --- Base de Fatos: Subdivisões Rítmicas (Figura, Multiplicador da Semínima) ---
figura_ritmica(semibreve,         4.0).
figura_ritmica(minima,            2.0).
figura_ritmica(seminima,          1.0).
figura_ritmica(colcheia_pontuada, 0.75).
figura_ritmica(colcheia,          0.5).
figura_ritmica(semicolcheia,      0.25).

% ============================================================================
% REGRA 1: Conversão de BPM para Segundos e Milissegundos
% ============================================================================

bpm_para_segundos(BPM, SegundosPorBatida) :-
    number(BPM),
    BPM > 0,
    SegundosPorBatida is 60.0 / BPM.

bpm_para_ms(BPM, MsPorBatida) :-
    bpm_para_segundos(BPM, Seg),
    MsPorBatida is Seg * 1000.0.

% ============================================================================
% REGRA 2: Verificação Lógica de Encaixe de Loop no Compasso
% ============================================================================

duracao_compasso(BPM, NomeCompasso, SegundosCompasso) :-
    compasso(NomeCompasso, Numerador, Denominador),
    bpm_para_segundos(BPM, SegSeminima),
    FatorUnidade is 4.0 / Denominador,
    SegundosCompasso is Numerador * SegSeminima * FatorUnidade.

loop_cabe_no_compasso(DuracaoLoopSeg, BPM, NomeCompasso, NumeroCompassos) :-
    number(DuracaoLoopSeg),
    DuracaoLoopSeg > 0,
    duracao_compasso(BPM, NomeCompasso, SegCompasso),
    Quociente is DuracaoLoopSeg / SegCompasso,
    Arredondado is round(Quociente),
    Arredondado >= 1,
    ErroResidual is abs(Quociente - Arredondado),
    ErroResidual < 1.0e-6,
    NumeroCompassos = Arredondado.

% ============================================================================
% REGRA 3: Cálculo de Delay Sincronizado ao BPM (ms, s e Amostras PCM)
% ============================================================================

delay_sincronizado(BPM, Figura, SampleRateHz, DelayMs, DelaySeg, AmostrasPCM) :-
    figura_ritmica(Figura, Multiplicador),
    bpm_para_segundos(BPM, SegBatida),
    number(SampleRateHz),
    SampleRateHz > 0,
    DelaySeg is SegBatida * Multiplicador,
    DelayMs is DelaySeg * 1000.0,
    AmostrasPCM is round(DelaySeg * SampleRateHz).

% ============================================================================
% SUÍTE DE CONSULTAS AUTOMATIZADAS DO PROJETO (120 BPM, 16.0 s, 44.100 Hz)
% ============================================================================

testar_loop(Duracao, BPM, Compasso) :-
    (   loop_cabe_no_compasso(Duracao, BPM, Compasso, N)
    ->  format('  [TRUE]  Loop de ~1f s em ~w BPM (~w) cabe em exatos ~w compassos.~n',
               [Duracao, BPM, Compasso, N])
    ;   format('  [FALSE] Loop de ~1f s em ~w BPM (~w) NAO fecha compasso inteiro.~n',
               [Duracao, BPM, Compasso])
    ).

executar_validacao_projeto :-
    writeln('=== VALIDACAO LOGICA DE TEMPO MUSICAL (PROLOG) ==='),
    bpm_para_segundos(120, Seg),
    bpm_para_ms(120, Ms),
    format('1) Conversao 120 BPM -> ~3f s por batida (~1f ms)~n~n', [Seg, Ms]),

    writeln('2) Verificacao de encaixe no compasso 4/4 (quaternario_simples):'),
    testar_loop(16.0, 120, quaternario_simples),
    testar_loop(15.0, 120, quaternario_simples),
    nl,

    writeln('3) Tabela de Delays sincronizados a 120 BPM @ 44.100 Hz (backtracking):'),
    forall(
        delay_sincronizado(120, Figura, 44100, DelayMs, DelaySeg, Amostras),
        format('  - Figura: ~w | Delay: ~1f ms (~3f s) | Offset: ~w amostras~n',
               [Figura, DelayMs, DelaySeg, Amostras])
    ).
