"""
Script de Comparação entre Paradigmas — Tempo de Execução e Linhas de Código (LOC)
Disciplinas: Paradigmas da Programação + Sistemas Multimídia (UNINASSAU)

1. Mede, no mesmo processo e interpretador, os efeitos das versões Imperativa e
   Funcional (Python) sobre o mesmo áudio, com aquecimento e rodadas intercaladas.
2. Integra os tempos do Orientado a Objetos (Java) lidos de `oo_metricas.json`
   (contrato descrito no README desta pasta); se ausente, a coluna fica "pendente".
3. Conta as LOC efetivas de cada módulo (Prolog incluído como informativo).
4. Gera `comparacao_paradigmas.csv`, `comparacao_loc.csv` e `comparacao_paradigmas.md`.

Uso (na raiz do repositório):
    py -3.12 dados_comparacao/medir_paradigmas.py [--rodadas 15]
"""

import argparse
import csv
import datetime
import gc
import glob
import importlib.util
import json
import os
import platform
import statistics
import sys
import time

sys.dont_write_bytecode = True  # não cria __pycache__ nas pastas dos módulos importados

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
AUDIO = os.path.join(RAIZ, "audios", "original", "audio_original.wav")
MOD_IMP = os.path.join(RAIZ, "codigo", "python_imperativo", "efeitos_imperativo.py")
MOD_FUNC = os.path.join(RAIZ, "codigo", "python_funcional", "efeitos_funcional.py")
PROLOG = os.path.join(RAIZ, "codigo", "prolog_logico", "tempo_musical.pl")
OO_JSON = os.path.join(PASTA, "oo_metricas.json")

PARADIGMAS = {"imperativo": "Imperativo (Python)", "funcional": "Funcional (Python)", "oo": "Orientado a Objetos (Java)"}
EFEITOS = {
    "ganho": "Ganho (-6 dB)",
    "fade": "Fade In/Out (2 s)",
    "delay": "Delay (500 ms, 3 ecos)",
    "normalizacao": "Normalização (-1 dBFS)",
    "filtro": "Filtro passa-baixas (1 kHz)",
    "cadeia_completa": "Cadeia completa",
}
# Efeitos que cada paradigma implementa, conforme PARAMETROS.md
IMPLEMENTA = {
    "imperativo": {"ganho", "fade", "delay", "cadeia_completa"},
    "funcional": {"ganho", "fade", "delay", "normalizacao", "cadeia_completa"},
    "oo": {"ganho", "fade", "delay", "filtro", "cadeia_completa"},
}


# ============================================================================
# CONTAGEM DE LOC EFETIVAS
# ============================================================================

def loc_python(caminho: str) -> int:
    """Mesma regra de `contar_loc_efetivas` do módulo imperativo (sem vazias, `#` e docstrings)."""
    em_docstring, loc = False, 0
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            s = linha.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith('"""') or s.startswith("'''"):
                if s.count(s[:3]) == 1:
                    em_docstring = not em_docstring
                continue
            if em_docstring:
                em_docstring = not ('"""' in s or "'''" in s)
                continue
            loc += 1
    return loc


def loc_com_blocos(caminho: str, comentario_linha: str) -> int:
    """Regra equivalente para Java (`//`) e Prolog (`%`): ignora linhas vazias, linhas que
    começam com comentário de linha e linhas dentro de blocos `/* ... */` / `/** ... */`."""
    em_bloco, loc = False, 0
    with open(caminho, encoding="utf-8") as f:
        for linha in f:
            s = linha.strip()
            if em_bloco:
                em_bloco = "*/" not in s
                continue
            if not s or s.startswith(comentario_linha):
                continue
            if s.startswith("/*"):
                em_bloco = "*/" not in s
                continue
            loc += 1
    return loc


def coletar_locs(oo: dict | None) -> list[tuple]:
    """Retorna linhas (paradigma, linguagem, arquivos, loc, fonte)."""
    locs = [
        ("Imperativo", "Python", "codigo/python_imperativo/efeitos_imperativo.py", loc_python(MOD_IMP), "contagem automática"),
        ("Funcional", "Python", "codigo/python_funcional/efeitos_funcional.py", loc_python(MOD_FUNC), "contagem automática"),
    ]
    arquivos_java = glob.glob(os.path.join(RAIZ, "codigo", "java_oo", "**", "*.java"), recursive=True)
    if arquivos_java:
        total = sum(loc_com_blocos(a, "//") for a in arquivos_java)
        locs.append(("Orientado a Objetos", "Java", "codigo/java_oo/**/*.java", total,
                     f"contagem automática ({len(arquivos_java)} arquivos)"))
    elif oo and "loc_modulo_completo" in oo:
        locs.append(("Orientado a Objetos", "Java", "codigo/java_oo/", int(oo["loc_modulo_completo"]), "oo_metricas.json"))
    else:
        locs.append(("Orientado a Objetos", "Java", "codigo/java_oo/", None, "pendente"))
    locs.append(("Lógico (informativo)", "Prolog", "codigo/prolog_logico/tempo_musical.pl",
                 loc_com_blocos(PROLOG, "%"), "contagem automática"))
    return locs


# ============================================================================
# MEDIÇÃO DE TEMPO (MESMO PROCESSO, MESMAS CONDIÇÕES)
# ============================================================================

def importar(nome: str, caminho: str):
    spec = importlib.util.spec_from_file_location(nome, caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def carregar_oo() -> dict | None:
    if not os.path.exists(OO_JSON):
        print("[AVISO] oo_metricas.json não encontrado: coluna Java ficará como 'pendente'.")
        return None
    try:
        with open(OO_JSON, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as erro:
        print(f"[AVISO] oo_metricas.json inválido ({erro}): coluna Java ficará como 'pendente'.")
        return None


def rodada_ms(preparar, executar):
    """Uma rodada cronometrada: `preparar()` fica fora do tempo; GC coletado antes e
    desligado durante a região medida. Retorna (ms, saída)."""
    entrada = preparar()
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter()
        saida = executar(entrada)
        t1 = time.perf_counter()
    finally:
        gc.enable()
    return (t1 - t0) * 1000.0, entrada if saida is None else saida  # in-place: saída = buffer


def medir_python(imp, func, original: list, taxa: int, rodadas: int) -> tuple[dict, dict]:
    """Mede cada efeito com 1 aquecimento por paradigma e `rodadas` rodadas intercaladas,
    alternando quem executa primeiro. Também confere a equivalência das saídas."""
    copiar = lambda: list(original)          # Imperativo muta o buffer: cópia fora do tempo
    tupla = tuple(original)
    mesma = lambda: tupla                    # Funcional: entrada imutável, sem cópia
    casos = {
        "ganho": {"imperativo": (copiar, lambda b: imp.aplicar_ganho_inplace(b, -6.0)),
                  "funcional": (mesma, lambda x: func.aplicar_ganho(x, -6.0))},
        "fade": {"imperativo": (copiar, lambda b: imp.aplicar_fade_inplace(b, taxa, 2.0, 2.0)),
                 "funcional": (mesma, lambda x: func.aplicar_fade(x, taxa, 2.0, 2.0))},
        "delay": {"imperativo": (copiar, lambda b: imp.aplicar_delay_inplace(b, taxa, 500.0, -6.0, 3)),
                  "funcional": (mesma, lambda x: func.aplicar_delay(x, taxa, 500.0, -6.0, 3))},
        "normalizacao": {"funcional": (mesma, lambda x: func.normalizar(x, -1.0))},
        "cadeia_completa": {"imperativo": (copiar, lambda b: imp.aplicar_cadeia_inplace(b, taxa)),
                            "funcional": (mesma, lambda x: func.aplicar_cadeia(x, taxa))},
    }
    tempos, equivalencia = {}, {}
    for efeito, por_paradigma in casos.items():
        ordem = list(por_paradigma)
        # Aquecimento (não cronometrado); as saídas servem para checar a equivalência
        saidas = {p: rodada_ms(*caso)[1] for p, caso in por_paradigma.items()}
        if len(saidas) == 2:
            equivalencia[efeito] = max(abs(a - b) for a, b in zip(saidas["imperativo"], saidas["funcional"]))
        del saidas

        amostras = {p: [] for p in ordem}
        for r in range(rodadas):
            for p in (ordem if r % 2 == 0 else ordem[::-1]):
                amostras[p].append(rodada_ms(*por_paradigma[p])[0])
        for p, ms in amostras.items():
            tempos[(p, efeito)] = {"media_ms": statistics.mean(ms), "desvio_padrao_ms": statistics.stdev(ms),
                                   "min_ms": min(ms), "max_ms": max(ms), "rodadas": rodadas}
        print(f"  - {efeito:16s} -> " + " | ".join(f"{p}: {tempos[(p, efeito)]['media_ms']:.2f} ms" for p in ordem))
    return tempos, equivalencia


# ============================================================================
# SAÍDAS (CSV E MARKDOWN)
# ============================================================================

def br(valor: float, casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


def escrever_csvs(tempos: dict, locs: list[tuple], oo: dict | None) -> None:
    with open(os.path.join(PASTA, "comparacao_paradigmas.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paradigma", "linguagem", "efeito", "media_ms", "desvio_padrao_ms", "min_ms", "max_ms", "rodadas", "status"])
        for p, rotulo in PARADIGMAS.items():
            nome, linguagem = rotulo[:-1].split(" (")
            status = "medido" if p != "oo" else ("importado_oo_metricas_json" if oo else "pendente")
            for efeito in EFEITOS:
                if efeito not in IMPLEMENTA[p]:
                    continue
                d = tempos.get((p, efeito))
                valores = [f"{d[c]:.3f}" for c in ("media_ms", "desvio_padrao_ms", "min_ms", "max_ms")] + [d["rodadas"]] if d else [""] * 5
                w.writerow([nome, linguagem, efeito, *valores, status if d else "pendente"])

    with open(os.path.join(PASTA, "comparacao_loc.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["paradigma", "linguagem", "arquivos", "loc_efetivas", "fonte"])
        w.writerows([(p, l, a, "" if n is None else n, fonte) for p, l, a, n, fonte in locs])


def celula(tempos: dict, p: str, efeito: str) -> str:
    if efeito not in IMPLEMENTA[p]:
        return "—"
    d = tempos.get((p, efeito))
    return f"{br(d['media_ms'])} ± {br(d['desvio_padrao_ms'])}" if d else "pendente"


def escrever_markdown(tempos, locs, equivalencia, oo, rodadas, n_amostras, taxa) -> str:
    data = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [
        "# Comparação entre Paradigmas — Métricas Consolidadas", "",
        f"> Gerado por `dados_comparacao/medir_paradigmas.py` em {data}. Execute o script novamente para atualizar.", "",
        f"## 1. Tempo de execução (ms) — média ± desvio padrão, {rodadas} rodadas", "",
        "| Efeito | " + " | ".join(PARADIGMAS.values()) + " | Funcional / Imperativo |",
        "| :--- |" + " ---: |" * (len(PARADIGMAS) + 1),
    ]
    for efeito, rotulo in EFEITOS.items():
        imp, func = tempos.get(("imperativo", efeito)), tempos.get(("funcional", efeito))
        razao = f"{br(func['media_ms'] / imp['media_ms'])}×" if imp and func else "—"
        md.append(f"| {rotulo} | " + " | ".join(celula(tempos, p, efeito) for p in PARADIGMAS) + f" | {razao} |")
    md += [
        "",
        "**—** = efeito não previsto para o paradigma em `PARAMETROS.md`; **pendente** = medição ainda não "
        "disponível. Razão > 1 indica que o Funcional foi mais lento. Mínimo e máximo de cada efeito estão em "
        "`comparacao_paradigmas.csv`.", "",
        "## 2. Linhas de código efetivas (LOC)", "",
        "| Paradigma | Linguagem | Arquivo(s) | LOC efetivas | Fonte |",
        "| :--- | :--- | :--- | ---: | :--- |",
        *(f"| {p} | {l} | `{a}` | {'pendente' if n is None else n} | {fonte} |" for p, l, a, n, fonte in locs),
        "",
        "LOC efetivas = linhas do módulo completo (efeitos + E/S + medição), excluindo linhas em branco, "
        "comentários e docstrings. O Prolog é informativo: não processa áudio, apenas regras de tempo musical.", "",
        "## 3. Ambiente de execução", "",
        f"- **Data:** {data}",
        f"- **Python:** {platform.python_implementation()} {platform.python_version()} ({platform.architecture()[0]})",
        f"- **Sistema operacional:** {platform.platform()}",
        f"- **CPU:** {platform.processor() or platform.machine()} ({os.cpu_count()} núcleos lógicos)",
        f"- **Entrada:** `audios/original/audio_original.wav` — {n_amostras} amostras, {taxa} Hz, mono 16-bit",
        f"- **Java (OO):** {oo.get('paradigma', 'importado de oo_metricas.json') if oo else 'pendente (aguardando oo_metricas.json)'}", "",
        "## 4. Metodologia", "",
        "- Imperativo e Funcional medidos no **mesmo processo**, mesmo interpretador e mesmo vetor de entrada, "
        "com `time.perf_counter()`; 1 execução de aquecimento por efeito e paradigma.",
        "- Rodadas **intercaladas** entre os paradigmas, alternando quem executa primeiro, para neutralizar "
        "efeitos de ordem (cache, frequência da CPU).",
        "- `gc.collect()` antes de cada rodada e coletor **desligado** durante a região cronometrada.",
        "- **Imperativo:** a cópia do buffer (`list(original)`) fica **fora** do tempo, pois o buffer é alterado "
        "no lugar. **Funcional:** a mesma tupla imutável é reutilizada; a alocação das novas tuplas (inclusive "
        "as intermediárias do `compose`) é inerente ao paradigma e entra no tempo.",
        "- Java (OO): tempos medidos pelo próprio módulo Java em JVM separada e importados de `oo_metricas.json`; "
        "a comparação com o Python deve considerar a diferença de runtime (JIT × interpretação).", "",
        "## 5. Equivalência numérica (Imperativo × Funcional)", "",
        "| Efeito | Diferença máxima absoluta entre as saídas |",
        "| :--- | ---: |",
        *(f"| {EFEITOS[e]} | {d:.3e} |" for e, d in equivalencia.items()),
        "",
        "Diferença zero confirma que os dois paradigmas fazem exatamente o mesmo processamento de sinal.", "",
    ]
    texto = "\n".join(md)
    with open(os.path.join(PASTA, "comparacao_paradigmas.md"), "w", encoding="utf-8") as f:
        f.write(texto)
    return texto


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # acentos corretos no console
    parser = argparse.ArgumentParser(description="Compara tempo de execução e LOC entre os paradigmas.")
    parser.add_argument("--rodadas", type=int, default=15, help="rodadas cronometradas por efeito (mínimo 2)")
    rodadas = parser.parse_args().rodadas
    if rodadas < 2:
        parser.error("--rodadas deve ser >= 2 (o desvio padrão exige ao menos 2 amostras).")

    imp = importar("efeitos_imperativo", MOD_IMP)
    func = importar("efeitos_funcional", MOD_FUNC)
    original, taxa = imp.carregar_wav_mono_16bit(AUDIO)
    print(f"[Comparação] {len(original)} amostras @ {taxa} Hz | {rodadas} rodadas por efeito (+1 aquecimento)")

    tempos, equivalencia = medir_python(imp, func, original, taxa, rodadas)
    oo = carregar_oo()
    if oo:
        for efeito, d in oo.get("tempos_execucao", {}).items():
            tempos[("oo", efeito)] = d
    locs = coletar_locs(oo)

    escrever_csvs(tempos, locs, oo)
    texto = escrever_markdown(tempos, locs, equivalencia, oo, rodadas, len(original), taxa)
    print("\n" + texto.split("## 3.")[0].rstrip() + "\n")
    for efeito, d in equivalencia.items():
        print(f"[Equivalência] {efeito:16s}: diferença máx. = {d:.3e} ({'OK' if d == 0 else 'DIVERGENTE'})")
    print("[Comparação] Gerados: comparacao_paradigmas.csv, comparacao_loc.csv, comparacao_paradigmas.md")


if __name__ == "__main__":
    main()
