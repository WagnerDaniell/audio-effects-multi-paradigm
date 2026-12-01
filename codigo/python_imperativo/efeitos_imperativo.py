"""
Paradigma Imperativo (Python) — Processamento de Efeitos de Áudio Digital
Disciplinas: Paradigmas da Programação + Sistemas Multimídia (UNINASSAU)

Características estritas do paradigma Imperativo adotadas neste módulo:
1. Estado mutável explícito: todos os procedimentos recebem a lista `amostras`
   e alteram os elementos NO LUGAR (`amostras[i] = ...`), retornando `None`.
2. Controle de fluxo explícito por índices: uso exclusivo de laços `for`
   iterando sobre posições do buffer de áudio (sem map, reduce ou comprehensions
   nas transformações de sinal).
3. Uso O(1) de memória auxiliar inclusive no Delay FIR de 3 ecos, obtido ao
   percorrer o buffer em ordem reversa (`n - 1` até `0`).
"""

import json
import math
import os
import statistics
import struct
import time
import wave


# ============================================================================
# PROCEDIMENTOS IMPERATIVOS DE EFEITOS DE ÁUDIO (MUTAÇÃO IN-PLACE)
# ============================================================================

def aplicar_ganho_inplace(amostras: list[float], ganho_db: float = -6.0) -> None:
    """Altera a amplitude de cada amostra no lugar usando fator linear 10^(dB/20)."""
    fator = 10.0 ** (ganho_db / 20.0)
    n = len(amostras)

    for i in range(n):
        novo_valor = amostras[i] * fator
        if novo_valor > 1.0:
            novo_valor = 1.0
        elif novo_valor < -1.0:
            novo_valor = -1.0
        amostras[i] = novo_valor


def aplicar_fade_inplace(
    amostras: list[float],
    sample_rate: int = 44100,
    fade_in_s: float = 2.0,
    fade_out_s: float = 2.0,
) -> None:
    """Aplica rampa linear de Fade In no início e Fade Out no final diretamente no buffer."""
    n = len(amostras)
    amostras_in = int(fade_in_s * sample_rate)
    amostras_out = int(fade_out_s * sample_rate)

    # Fade In linear: 0.0 -> 1.0 nas primeiras 88.200 amostras (0 a 2 s)
    for i in range(amostras_in):
        if i < n:
            envelope = i / amostras_in
            amostras[i] = amostras[i] * envelope

    # Fade Out linear: 1.0 -> 0.0 nas últimas 88.200 amostras (14 a 16 s)
    inicio_out = n - amostras_out
    for k in range(amostras_out):
        indice = inicio_out + k
        if 0 <= indice < n:
            envelope = (amostras_out - 1 - k) / amostras_out
            amostras[indice] = amostras[indice] * envelope


def aplicar_delay_inplace(
    amostras: list[float],
    sample_rate: int = 44100,
    atraso_ms: float = 500.0,
    decaimento_db: float = -6.0,
    num_ecos: int = 3,
) -> None:
    """Aplica Delay regular sincronizado (500 ms = 1 batida em 120 BPM, 3 ecos) no lugar.
    Percorre o vetor de trás para frente para não sobrescrever amostras passadas x[i - k*D]
    antes de lê-las, garantindo O(1) de memória extra."""
    n = len(amostras)
    atraso_amostras = int((atraso_ms / 1000.0) * sample_rate)
    fator_eco = 10.0 ** (decaimento_db / 20.0)

    for i in range(n - 1, -1, -1):
        soma = amostras[i]
        ganho_k = fator_eco

        for k in range(1, num_ecos + 1):
            indice_passado = i - (k * atraso_amostras)
            if indice_passado >= 0:
                soma = soma + (ganho_k * amostras[indice_passado])
            ganho_k = ganho_k * fator_eco

        if soma > 1.0:
            soma = 1.0
        elif soma < -1.0:
            soma = -1.0
        amostras[i] = soma


def aplicar_cadeia_inplace(amostras: list[float], sample_rate: int = 44100) -> None:
    """Aplica sequencialmente Ganho (-6 dB) -> Delay (500 ms) -> Fade In/Out (2 s)
    mutando o mesmo buffer de estado."""
    aplicar_ganho_inplace(amostras, ganho_db=-6.0)
    aplicar_delay_inplace(amostras, sample_rate=sample_rate, atraso_ms=500.0, decaimento_db=-6.0, num_ecos=3)
    aplicar_fade_inplace(amostras, sample_rate=sample_rate, fade_in_s=2.0, fade_out_s=2.0)


# ============================================================================
# E/S DE ARQUIVOS WAV PCM 16-BIT MONO E EXECUÇÃO / MÉTRICAS
# ============================================================================

def carregar_wav_mono_16bit(caminho: str) -> tuple[list[float], int]:
    with wave.open(caminho, "rb") as wf:
        canais = wf.getnchannels()
        largura = wf.getsampwidth()
        taxa = wf.getframerate()
        n_frames = wf.getnframes()
        bruto = wf.readframes(n_frames)

    if canais != 1 or largura != 2:
        raise ValueError(f"Esperado WAV Mono 16-bit, recebido {canais} canal(is) e {largura*8}-bit.")

    inteiros = struct.unpack(f"<{n_frames}h", bruto)
    amostras = [0.0] * n_frames
    for i in range(n_frames):
        amostras[i] = inteiros[i] / 32768.0
    return amostras, taxa


def salvar_wav_mono_16bit(caminho: str, amostras: list[float], sample_rate: int) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    n = len(amostras)
    inteiros = [0] * n
    for i in range(n):
        val = int(round(amostras[i] * 32768.0))
        if val > 32767:
            val = 32767
        elif val < -32768:
            val = -32768
        inteiros[i] = val

    dados = struct.pack(f"<{n}h", *inteiros)
    with wave.open(caminho, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(dados)


def contar_loc_efetivas(caminho_arquivo: str) -> int:
    """Conta linhas físicas de código (excluindo linhas vazias, comentários e docstrings)."""
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        linhas = f.readlines()

    em_docstring = False
    loc = 0
    for linha in linhas:
        s = linha.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith('"""') or s.startswith("'''"):
            aspas = s[:3]
            if s.count(aspas) == 1:
                em_docstring = not em_docstring
            continue
        if em_docstring:
            if '"""' in s or "'''" in s:
                em_docstring = False
            continue
        loc += 1
    return loc


def medir_tempo_procedimento(original: list[float], proc, rodadas: int = 15) -> dict:
    # Aquecimento (warmup)
    copia_warmup = list(original)
    proc(copia_warmup)

    tempos_ms = []
    for _ in range(rodadas):
        buffer_trabalho = list(original)
        t0 = time.perf_counter()
        proc(buffer_trabalho)
        t1 = time.perf_counter()
        tempos_ms.append((t1 - t0) * 1000.0)

    return {
        "media_ms": round(statistics.mean(tempos_ms), 3),
        "desvio_padrao_ms": round(statistics.stdev(tempos_ms), 3),
        "min_ms": round(min(tempos_ms), 3),
        "max_ms": round(max(tempos_ms), 3),
        "rodadas": rodadas,
    }


def main() -> None:
    raiz = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    caminho_entrada = os.path.join(raiz, "audios", "original", "audio_original.wav")
    pasta_saida = os.path.join(raiz, "audios", "imperativo")

    original, taxa = carregar_wav_mono_16bit(caminho_entrada)
    print(f"[Imperativo] Carregado: {len(original)} amostras ({len(original)/taxa:.2f}s @ {taxa} Hz)")

    # 1. Ganho (-6,0 dB)
    buf_ganho = list(original)
    aplicar_ganho_inplace(buf_ganho, ganho_db=-6.0)
    salvar_wav_mono_16bit(os.path.join(pasta_saida, "imp_ganho.wav"), buf_ganho, taxa)

    # 2. Fade In (0-2s) e Fade Out (14-16s)
    buf_fade = list(original)
    aplicar_fade_inplace(buf_fade, sample_rate=taxa, fade_in_s=2.0, fade_out_s=2.0)
    salvar_wav_mono_16bit(os.path.join(pasta_saida, "imp_fade.wav"), buf_fade, taxa)

    # 3. Delay (500 ms, -6 dB, 3 ecos)
    buf_delay = list(original)
    aplicar_delay_inplace(buf_delay, sample_rate=taxa, atraso_ms=500.0, decaimento_db=-6.0, num_ecos=3)
    salvar_wav_mono_16bit(os.path.join(pasta_saida, "imp_delay.wav"), buf_delay, taxa)

    # 4. Cadeia completa (Ganho -> Delay -> Fade)
    buf_cadeia = list(original)
    aplicar_cadeia_inplace(buf_cadeia, sample_rate=taxa)
    salvar_wav_mono_16bit(os.path.join(pasta_saida, "imp_cadeia.wav"), buf_cadeia, taxa)

    print(f"[Imperativo] 4 arquivos WAV exportados em: {pasta_saida}")

    # Medição de tempo e LOC para apoiar a comparação entre paradigmas
    metricas = {
        "paradigma": "Imperativo (Python 3.12 - mutacao in-place)",
        "loc_modulo_completo": contar_loc_efetivas(__file__),
        "amostras_processadas": len(original),
        "sample_rate_hz": taxa,
        "tempos_execucao": {
            "ganho": medir_tempo_procedimento(original, lambda b: aplicar_ganho_inplace(b, -6.0)),
            "fade": medir_tempo_procedimento(original, lambda b: aplicar_fade_inplace(b, taxa, 2.0, 2.0)),
            "delay": medir_tempo_procedimento(original, lambda b: aplicar_delay_inplace(b, taxa, 500.0, -6.0, 3)),
            "cadeia_completa": medir_tempo_procedimento(original, lambda b: aplicar_cadeia_inplace(b, taxa)),
        },
    }

    caminho_metricas = os.path.join(raiz, "dados_comparacao", "imperativo_metricas.json")
    os.makedirs(os.path.dirname(caminho_metricas), exist_ok=True)
    with open(caminho_metricas, "w", encoding="utf-8") as f:
        json.dump(metricas, f, indent=2, ensure_ascii=False)

    for nome, dados in metricas["tempos_execucao"].items():
        print(f"  - {nome:16s}: {dados['media_ms']:7.3f} ± {dados['desvio_padrao_ms']:.3f} ms")
    print(f"[Imperativo] LOC efetivas: {metricas['loc_modulo_completo']} | Metricas salvas em {caminho_metricas}")


if __name__ == "__main__":
    main()
