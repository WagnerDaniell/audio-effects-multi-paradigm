# Processamento de Efeitos de Áudio em Múltiplos Paradigmas

Trabalho integrado das disciplinas de **Paradigmas da Programação** e **Sistemas Multimídia** — **UNINASSAU (Prof. Filipe Araujo)**.

## Equipe
- **Wagner Daniel Malta Rodrigues** (`@WagnerDaniell`) — `wagnerdaniell06@gmail.com`
- **Sidney Cirino de Souza Filho** (`@SidneyCirinoSF`) — `sidneycirinosf@gmail.com`
- **Fabricio Batista de Araújo** (`@Cibr0`) — `fabriciobatista2005@gmail.com`
- **Pedro Henrique Vasconcellos Valença** (`@PedroValencav2`) — `pedrovalenca3@gmail.com`
- **Joalison Joaquim da Silva** (`@Joalison7`) — `joalisonalison970@gmail.com`

## Estrutura do Repositório
```text
audio-effects-multi-paradigm/
├── PARAMETROS.md              # Contrato técnico de dB, ms, s, BPM e fórmulas
├── audios/
│   ├── original/              # Áudio base (16s, WAV, Mono, 44.1 kHz, 120 BPM)
│   ├── imperativo/            # Saídas do paradigma Imperativo (Python)
│   ├── funcional/             # Saídas do paradigma Funcional (Python)
│   ├── oo/                    # Saídas do paradigma Orientado a Objetos (Java)
│   └── audacity/              # Saídas de referência geradas no Audacity
├── codigo/
│   ├── python_imperativo/     # Laços for e estado mutável (in-place)
│   ├── python_funcional/      # Funções puras: map, reduce e compose
│   ├── java_oo/               # Interface Efeito, Ganho, Fade, Delay, Filtro e Rack
│   └── prolog_logico/         # Regras de BPM, compasso e delay sincronizado
├── dados_comparacao/          # Benchmarks de tempo de execução e contagem de LOC
├── prints_ondas/              # Prints comparativos Código vs. Audacity
└── paper/                     # Artigo científico no Modelo Oficial da SBC (4 a 6 págs)
```

> Consulte [`PARAMETROS.md`](./PARAMETROS.md) antes de implementar qualquer efeito ou exportar áudios no Audacity.
