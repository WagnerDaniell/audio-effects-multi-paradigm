"""
Paradigma Funcional (Python) — Processamento de Efeitos de Áudio Digital
Disciplinas: Paradigmas da Programação + Sistemas Multimídia (UNINASSAU)

Características estritas do paradigma Funcional adotadas neste módulo:
1. Imutabilidade: as amostras trafegam como `tuple` (contêiner imutável). Nenhum
   efeito altera o sinal de entrada; todos retornam uma NOVA tupla.
2. Funções puras: a saída depende apenas dos argumentos, sem efeitos colaterais,
   sem acumuladores mutáveis e sem atribuições por índice (`x[i] = ...`).
3. Funções de ordem superior: `map` (Ganho), `functools.reduce` (pico da
   Normalização e soma dos ecos do Delay), `itertools.accumulate` (ganhos dos ecos)
   e `compose` (Cadeia Completa), com aplicação parcial via `functools.partial`.
4. Núcleo funcional, casca imperativa: apenas as seções de E/S (leitura/gravação
   de WAV, relógio e console) usam laços explícitos, isolando os efeitos
   colaterais fora das funções de efeito de áudio, que permanecem 100% puras.
5. Fidelidade bit a bit: a aritmética de ponto flutuante replica exatamente a do
   módulo Imperativo, de modo que os WAVs de Ganho, Fade, Delay e Cadeia são
   idênticos byte a byte aos arquivos `imp_*.wav`.
"""

import json
import operator
import os
import statistics
import struct
import time
import wave
from functools import partial, reduce
from itertools import accumulate, repeat


# ============================================================================
# FUNÇÕES AUXILIARES PURAS (CLAMP E COMPOSIÇÃO)
# ============================================================================

def limitar(valor: float, minimo: float = -1.0, maximo: float = 1.0) -> float:
    """Restringe (clamp) um valor ao intervalo [minimo, maximo] sem alterar estado."""
    return max(minimo, min(maximo, valor))


def compose(*funcoes):
    """Composição matemática de funções unárias (da direita para a esquerda):
    compose(f, g, h)(x) == f(g(h(x)))."""
    return reduce(lambda f, g: lambda x: f(g(x)), funcoes, lambda x: x)


# ============================================================================
# FUNÇÕES PURAS DE EFEITOS DE ÁUDIO (RETORNAM NOVAS TUPLAS)
# ============================================================================

def aplicar_ganho(amostras, ganho_db: float = -6.0) -> tuple[float, ...]:
    """Multiplica cada amostra pelo fator linear 10^(dB/20) via `map`, com clamp em [-1, 1]."""
    fator = 10.0 ** (ganho_db / 20.0)
    return tuple(map(lambda x: limitar(x * fator), amostras))


def normalizar(amostras, alvo_db: float = -1.0) -> tuple[float, ...]:
    """Escala o sinal para que o pico absoluto atinja `alvo_db` dBFS.
    O pico é obtido de forma declarativa com `reduce(max, map(abs, x))`."""
    alvo = 10.0 ** (alvo_db / 20.0)
    pico = reduce(max, map(abs, amostras), 0.0)
    if pico == 0.0:
        return tuple(amostras)
    escala = alvo / pico
    return tuple(map(lambda x: x * escala, amostras))


def aplicar_fade(
    amostras,
    sample_rate: int = 44100,
    fade_in_s: float = 2.0,
    fade_out_s: float = 2.0,
) -> tuple[float, ...]:
    """Aplica rampa linear de Fade In no início e Fade Out no final, gerando nova tupla.
    Cada amostra é calculada por uma função pura do seu índice, na mesma ordem de
    operações do Imperativo: (x * envelope_in) * envelope_out."""
    n = len(amostras)
    amostras_in = int(fade_in_s * sample_rate)
    amostras_out = int(fade_out_s * sample_rate)
    inicio_out = n - amostras_out

    def fade_in(i: int, x: float) -> float:
        # Fade In linear: 0.0 -> 1.0 nas primeiras 88.200 amostras (0 a 2 s)
        return x * (i / amostras_in) if i < amostras_in else x

    def fade_out(i: int, x: float) -> float:
        # Fade Out linear: 1.0 -> 0.0 nas últimas 88.200 amostras (14 a 16 s)
        k = i - inicio_out
        return x * ((amostras_out - 1 - k) / amostras_out) if k >= 0 else x

    return tuple(map(lambda i, x: fade_out(i, fade_in(i, x)), range(n), amostras))


def aplicar_delay(
    amostras,
    sample_rate: int = 44100,
    atraso_ms: float = 500.0,
    decaimento_db: float = -6.0,
    num_ecos: int = 3,
) -> tuple[float, ...]:
    """Aplica Delay regular sincronizado (500 ms = 1 batida em 120 BPM, 3 ecos) como
    filtro FIR sobre o sinal ORIGINAL: y[n] = x[n] + sum_k g^k * x[n - k*D].
    Como a entrada é imutável, não há risco de ler amostras já processadas."""
    x = tuple(amostras)
    atraso_amostras = int((atraso_ms / 1000.0) * sample_rate)
    fator_eco = 10.0 ** (decaimento_db / 20.0)

    # Ganhos g, g*g, (g*g)*g, ... por multiplicação sucessiva (idêntico ao Imperativo)
    ecos = tuple(zip(
        map(lambda k: k * atraso_amostras, range(1, num_ecos + 1)),
        accumulate(repeat(fator_eco, num_ecos), operator.mul),
    ))

    def somar_eco(i: int, soma: float, eco: tuple[int, float]) -> float:
        deslocamento, ganho_k = eco
        indice_passado = i - deslocamento
        return soma + (ganho_k * x[indice_passado]) if indice_passado >= 0 else soma

    def amostra_saida(i: int) -> float:
        return limitar(reduce(partial(somar_eco, i), ecos, x[i]))

    return tuple(map(amostra_saida, range(len(x))))


def aplicar_cadeia(amostras, sample_rate: int = 44100) -> tuple[float, ...]:
    """Cadeia Completa Ganho (-6 dB) -> Delay (500 ms) -> Fade In/Out (2 s) construída
    por composição: compose(fade, delay, ganho)(x) == fade(delay(ganho(x)))."""
    cadeia = compose(
        partial(aplicar_fade, sample_rate=sample_rate, fade_in_s=2.0, fade_out_s=2.0),
        partial(aplicar_delay, sample_rate=sample_rate, atraso_ms=500.0, decaimento_db=-6.0, num_ecos=3),
        partial(aplicar_ganho, ganho_db=-6.0),
    )
    return cadeia(amostras)


# ============================================================================
# E/S DE ARQUIVOS WAV PCM 16-BIT MONO E EXECUÇÃO / MÉTRICAS
# ============================================================================

def carregar_wav_mono_16bit(caminho: str) -> tuple[tuple[float, ...], int]:
    with wave.open(caminho, "rb") as wf:
        canais = wf.getnchannels()
        largura = wf.getsampwidth()
        taxa = wf.getframerate()
        n_frames = wf.getnframes()
        bruto = wf.readframes(n_frames)

    if canais != 1 or largura != 2:
        raise ValueError(f"Esperado WAV Mono 16-bit, recebido {canais} canal(is) e {largura*8}-bit.")

    inteiros = struct.unpack(f"<{n_frames}h", bruto)
    return tuple(map(lambda v: v / 32768.0, inteiros)), taxa


def para_pcm16(valor: float) -> int:
    """Converte uma amostra em ponto flutuante para inteiro 16-bit com saturação."""
    return max(-32768, min(32767, int(round(valor * 32768.0))))


def salvar_wav_mono_16bit(caminho: str, amostras, sample_rate: int) -> None:
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    inteiros = tuple(map(para_pcm16, amostras))
    dados = struct.pack(f"<{len(inteiros)}h", *inteiros)
    with wave.open(caminho, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(dados)


def _passo_loc(estado: tuple[bool, int], linha: str) -> tuple[bool, int]:
    """Transição pura do contador de LOC: estado = (em_docstring, loc)."""
    em_docstring, loc = estado
    s = linha.strip()
    if not s or s.startswith("#"):
        return estado
    if s.startswith('"""') or s.startswith("'''"):
        aspas = s[:3]
        return (not em_docstring if s.count(aspas) == 1 else em_docstring, loc)
    if em_docstring:
        return (not ('"""' in s or "'''" in s), loc)
    return (em_docstring, loc + 1)


def contar_loc_efetivas(caminho_arquivo: str) -> int:
    """Conta linhas físicas de código (excluindo linhas vazias, comentários e docstrings).
    Mesma regra do módulo Imperativo, expressa como `reduce` sobre as linhas."""
    with open(caminho_arquivo, "r", encoding="utf-8") as f:
        linhas = f.readlines()
    return reduce(_passo_loc, linhas, (False, 0))[1]


def cronometrar_ms(funcao, entrada) -> float:
    """Executa `funcao(entrada)` uma vez e devolve o tempo decorrido em milissegundos."""
    t0 = time.perf_counter()
    funcao(entrada)
    return (time.perf_counter() - t0) * 1000.0


def medir_tempo_funcao(original, funcao, rodadas: int = 15) -> dict:
    # Medição de tempo é intrinsecamente impura (lê o relógio): fica na casca imperativa.
    # Aquecimento (warmup). Como as funções são puras, a mesma entrada é reutilizada.
    funcao(original)
    tempos_ms = []
    for _ in range(rodadas):
        tempos_ms.append(cronometrar_ms(funcao, original))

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
    pasta_saida = os.path.join(raiz, "audios", "funcional")

    original, taxa = carregar_wav_mono_16bit(caminho_entrada)
    print(f"[Funcional] Carregado: {len(original)} amostras ({len(original)/taxa:.2f}s @ {taxa} Hz)")

    # Tabela declarativa (arquivo de saída, função unária) — cada efeito parte do original
    efeitos = (
        ("func_ganho.wav", partial(aplicar_ganho, ganho_db=-6.0)),
        ("func_normalizado.wav", partial(normalizar, alvo_db=-1.0)),
        ("func_fade.wav", partial(aplicar_fade, sample_rate=taxa, fade_in_s=2.0, fade_out_s=2.0)),
        ("func_delay.wav", partial(aplicar_delay, sample_rate=taxa, atraso_ms=500.0, decaimento_db=-6.0, num_ecos=3)),
        ("func_cadeia.wav", partial(aplicar_cadeia, sample_rate=taxa)),
    )
    # Casca imperativa: escrita em disco é efeito colateral, por isso usa laço explícito
    # em vez de `map` (map fica reservado às transformações puras do sinal).
    for nome_arquivo, efeito in efeitos:
        salvar_wav_mono_16bit(os.path.join(pasta_saida, nome_arquivo), efeito(original), taxa)

    print(f"[Funcional] {len(efeitos)} arquivos WAV exportados em: {pasta_saida}")

    # Medição de tempo e LOC para apoiar a comparação entre paradigmas
    nomes_metricas = ("ganho", "normalizacao", "fade", "delay", "cadeia_completa")
    metricas = {
        "paradigma": "Funcional (Python 3.12 - funcoes puras, map/reduce/compose)",
        "loc_modulo_completo": contar_loc_efetivas(__file__),
        "amostras_processadas": len(original),
        "sample_rate_hz": taxa,
        "tempos_execucao": dict(zip(
            nomes_metricas,
            map(lambda par: medir_tempo_funcao(original, par[1]), efeitos),
        )),
    }

    caminho_metricas = os.path.join(raiz, "dados_comparacao", "funcional_metricas.json")
    os.makedirs(os.path.dirname(caminho_metricas), exist_ok=True)
    with open(caminho_metricas, "w", encoding="utf-8") as f:
        json.dump(metricas, f, indent=2, ensure_ascii=False)

    for nome, dados in metricas["tempos_execucao"].items():
        print(f"  - {nome:16s}: {dados['media_ms']:7.3f} ± {dados['desvio_padrao_ms']:.3f} ms")
    print(f"[Funcional] LOC efetivas: {metricas['loc_modulo_completo']} | Metricas salvas em {caminho_metricas}")


if __name__ == "__main__":
    main()
