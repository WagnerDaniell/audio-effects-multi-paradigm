"""
Gerador determinístico do áudio base oficial do projeto:
audios/original/audio_original.wav

Especificações (conforme PARAMETROS.md):
- Duração exata: 16,0 s (8 compassos 4/4 completos em 120 BPM)
- Formato: WAV (RIFF PCM 16-bit signed little-endian)
- Canais: Mono (1 canal)
- Taxa de amostragem: 44.100 Hz (705.600 amostras)
- Pico calibrado: 0.50 (-6,02 dBFS), evitando clipping em qualquer efeito (inclusive Delay)
  e deixando margem clara para Normalização (-1,0 dBFS) e Ganho (-6,0 dB).
"""

import math
import os
import struct
import wave

SAMPLE_RATE = 44100
DURATION_SEC = 16.0
BPM = 120.0
BEAT_SEC = 60.0 / BPM  # 0.5 s por batida
TOTAL_SAMPLES = int(SAMPLE_RATE * DURATION_SEC)  # 705.600 amostras
TARGET_PEAK = 0.50  # -6.02 dBFS


def sintetizar_nota(freq_hz: float, duracao_s: float, n_amostras: int) -> list[float]:
    """Sintetiza uma nota com série harmônica rica (fundamental + harmônicos acima de 1 kHz)
    e envelope ADSR percussivo suave."""
    sinal = [0.0] * n_amostras
    ataque = int(0.012 * SAMPLE_RATE)

    for i in range(n_amostras):
        t = i / SAMPLE_RATE
        if t > duracao_s:
            break

        # Envelope com ataque rápido (12 ms) e decaimento exponencial musical
        if i < ataque:
            env = i / ataque
        else:
            env = math.exp(-4.2 * (t - 0.012))

        # Série harmônica (inclui harmônicos > 1000 Hz para evidenciar o Filtro Passa-Baixas)
        amostra = (
            1.00 * math.sin(2.0 * math.pi * freq_hz * t)
            + 0.45 * math.sin(2.0 * math.pi * (2.0 * freq_hz) * t)
            + 0.25 * math.sin(2.0 * math.pi * (3.0 * freq_hz) * t)
            + 0.18 * math.sin(2.0 * math.pi * (5.0 * freq_hz) * t)
            + 0.12 * math.sin(2.0 * math.pi * (7.0 * freq_hz) * t)
        )
        sinal[i] = env * amostra

    return sinal


def sintetizar_acorde(freqs_hz: list[float], duracao_s: float, n_amostras: int) -> list[float]:
    """Sintetiza um acorde curto (staccato) somando as notas constituintes."""
    acumulado = [0.0] * n_amostras
    fator = 1.0 / len(freqs_hz)
    for f in freqs_hz:
        nota = sintetizar_nota(f, duracao_s, n_amostras)
        for i in range(n_amostras):
            acumulado[i] += nota[i] * fator
    return acumulado


def gerar_audio_base() -> list[float]:
    """Constrói os 8 compassos 4/4 a 120 BPM (32 batidas = 16,0 s).
    - Compassos 1..3 e 5..7: arpejos melódicos (Am - F - C)
    - Compasso 4 (6,0 s a 8,0 s): acorde G staccato na batida 1 seguido de pausa nas batidas 2, 3 e 4
      (permite visualizar nitidamente os 3 ecos de 500 ms do efeito Delay na forma de onda!)
    - Compasso 8 (14,0 s a 16,0 s): arpejo G completo nas 4 batidas
      (permite visualizar nitidamente a rampa linear do efeito Fade Out!)
    """
    buffer = [0.0] * TOTAL_SAMPLES
    amostras_por_batida = int(BEAT_SEC * SAMPLE_RATE)  # 22.050 amostras

    compassos = [
        # Ciclo 1 (0,0 s a 8,0 s)
        [220.00, 261.63, 329.63, 440.00],  # Compasso 1 (0-2s): Am (evidencia o Fade In!)
        [174.61, 220.00, 261.63, 349.23],  # Compasso 2 (2-4s): F
        [261.63, 329.63, 392.00, 523.25],  # Compasso 3 (4-6s): C
        "STACCATO_G",                      # Compasso 4 (6-8s): G na batida 1 + pausa (evidencia os 3 ecos do Delay!)
        # Ciclo 2 (8,0 s a 16,0 s)
        [220.00, 261.63, 329.63, 440.00],  # Compasso 5 (8-10s): Am
        [174.61, 220.00, 261.63, 349.23],  # Compasso 6 (10-12s): F
        [261.63, 329.63, 392.00, 523.25],  # Compasso 7 (12-14s): C
        [196.00, 246.94, 293.66, 392.00],  # Compasso 8 (14-16s): G completo (evidencia o Fade Out!)
    ]

    for idx_compasso, padrao in enumerate(compassos):
        inicio_compasso = idx_compasso * 4 * amostras_por_batida

        if padrao == "STACCATO_G":
            acorde = sintetizar_acorde([196.00, 246.94, 293.66, 392.00], 0.32, amostras_por_batida)
            for i in range(amostras_por_batida):
                buffer[inicio_compasso + i] += acorde[i] * 1.15
        else:
            for batida, freq in enumerate(padrao):
                inicio_batida = inicio_compasso + batida * amostras_por_batida
                nota = sintetizar_nota(freq, 0.46, amostras_por_batida)
                for i in range(amostras_por_batida):
                    buffer[inicio_batida + i] += nota[i]

    # Calibrar pico exato em TARGET_PEAK (0.50 = -6.02 dBFS)
    pico_atual = max(abs(x) for x in buffer)
    escala = TARGET_PEAK / pico_atual
    for i in range(TOTAL_SAMPLES):
        buffer[i] *= escala

    return buffer


def salvar_wav_mono_16bit(caminho: str, amostras: list[float], sample_rate: int = SAMPLE_RATE) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    pcm_ints = [max(-32768, min(32767, int(round(x * 32768.0)))) for x in amostras]
    dados_binarios = struct.pack(f"<{len(pcm_ints)}h", *pcm_ints)

    with wave.open(caminho, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # 16-bit = 2 bytes
        wf.setframerate(sample_rate)
        wf.writeframes(dados_binarios)


if __name__ == "__main__":
    raiz_projeto = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    destino = os.path.join(raiz_projeto, "audios", "original", "audio_original.wav")
    sinal = gerar_audio_base()
    salvar_wav_mono_16bit(destino, sinal)
    pico_db = 20.0 * math.log10(max(abs(x) for x in sinal))
    print(f"[OK] Gerado: {destino}")
    print(f"     Amostras: {len(sinal)} | Duracao: {len(sinal)/SAMPLE_RATE:.2f}s | Taxa: {SAMPLE_RATE} Hz | Pico: {pico_db:.2f} dBFS")
