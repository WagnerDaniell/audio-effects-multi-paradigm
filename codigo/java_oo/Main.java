package java_oo;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

public class Main {
    private static final String INPUT_PATH = "audios/original/audio_original.wav";
    private static final String OUTPUT_DIR = "audios/oo/";
    private static final String METRICS_JSON_PATH = "dados_comparacao/oo_metricas.json";
    private static final int AQUECIMENTOS = 5;
    private static final int RODADAS = 15;

    private static class Estatistica {
        final double mediaMs;
        final double desvioPadraoMs;
        final double minMs;
        final double maxMs;

        Estatistica(double mediaMs, double desvioPadraoMs, double minMs, double maxMs) {
            this.mediaMs = mediaMs;
            this.desvioPadraoMs = desvioPadraoMs;
            this.minMs = minMs;
            this.maxMs = maxMs;
        }
    }

    public static void main(String[] args) {
        try {
            AudioWavIO.DadosAudio audio = AudioWavIO.lerWav(INPUT_PATH);
            float fs = audio.formato.getSampleRate();

            // Instanciação dos efeitos conforme PARAMETROS.md
            Efeito ganho = new Ganho(-6.0);
            Efeito fade = new Fade(2.0);
            Efeito delay = new Delay(500.0, -6.0, 3);
            Efeito filtro = new Filtro(1000.0);

            // Cadeia completa oficial: Ganho (-6 dB) -> Delay (500 ms) -> Fade In/Out (2 s)
            RackDeEfeitos rack = new RackDeEfeitos()
                    .adicionar(ganho)
                    .adicionar(delay)
                    .adicionar(fade);

            System.out.println("=== Processamento DSP - Paradigma Orientado a Objetos (Java) ===");
            System.out.printf(Locale.US, "Entrada: %s | Amostras: %d | Taxa: %.0f Hz | Aquecimentos: %d | Rodadas: %d%n%n",
                    INPUT_PATH, audio.amostras.length, fs, AQUECIMENTOS, RODADAS);

            Map<String, Estatistica> metricas = new LinkedHashMap<>();
            metricas.put("ganho", medirEExportar(ganho, audio, fs, OUTPUT_DIR + "oo_ganho.wav"));
            metricas.put("fade", medirEExportar(fade, audio, fs, OUTPUT_DIR + "oo_fade.wav"));
            metricas.put("delay", medirEExportar(delay, audio, fs, OUTPUT_DIR + "oo_delay.wav"));
            metricas.put("filtro", medirEExportar(filtro, audio, fs, OUTPUT_DIR + "oo_filtro.wav"));
            metricas.put("cadeia_completa", medirEExportar(rack, audio, fs, OUTPUT_DIR + "oo_cadeia.wav"));

            int locTotal = contarLocEfetivasJava(Paths.get("codigo/java_oo"));
            salvarMetricasJson(Paths.get(METRICS_JSON_PATH), locTotal, audio.amostras.length, Math.round(fs), metricas);

            System.out.printf("%n[Java OO] LOC efetivas: %d | Métricas salvas em: %s%n", locTotal, METRICS_JSON_PATH);

        } catch (Exception e) {
            System.err.println("Erro ao processar áudio: " + e.getMessage());
            e.printStackTrace();
            System.exit(1);
        }
    }

    private static Estatistica medirEExportar(Efeito efeito, AudioWavIO.DadosAudio audio, float fs, String destino) throws Exception {
        double[] saidaReferencia = null;

        // Aquecimento do compilador JIT (HotSpot C1/C2)
        for (int w = 0; w < AQUECIMENTOS; w++) {
            saidaReferencia = efeito.processar(audio.amostras, fs);
        }
        AudioWavIO.salvarWav(destino, saidaReferencia, audio.formato);

        // Rodadas cronometradas (System.nanoTime apenas em torno de processar)
        double[] tempos = new double[RODADAS];
        double soma = 0.0;
        double min = Double.POSITIVE_INFINITY;
        double max = Double.NEGATIVE_INFINITY;

        for (int r = 0; r < RODADAS; r++) {
            System.gc();
            long t0 = System.nanoTime();
            double[] res = efeito.processar(audio.amostras, fs);
            long t1 = System.nanoTime();

            if (res.length == 0) {
                throw new IllegalStateException("Saída vazia inesperada");
            }
            double ms = (t1 - t0) / 1_000_000.0;
            tempos[r] = ms;
            soma += ms;
            if (ms < min) min = ms;
            if (ms > max) max = ms;
        }

        double media = soma / RODADAS;
        double somaQuadrados = 0.0;
        for (double t : tempos) {
            double diff = t - media;
            somaQuadrados += diff * diff;
        }
        double dp = Math.sqrt(somaQuadrados / (RODADAS - 1));

        System.out.printf(Locale.US, "[Java OO] %-42s | Média: %7.3f ± %6.3f ms | Arquivo: %s%n",
                efeito.getNome(), media, dp, destino);

        return new Estatistica(media, dp, min, max);
    }

    private static int contarLocEfetivasJava(Path pastaJava) throws Exception {
        int total = 0;
        File[] arquivos = pastaJava.toFile().listFiles((dir, name) -> name.endsWith(".java"));
        if (arquivos == null) return 0;

        for (File arq : arquivos) {
            List<String> linhas = Files.readAllLines(arq.toPath(), StandardCharsets.UTF_8);
            boolean emBloco = false;
            for (String linha : linhas) {
                String s = linha.trim();
                if (emBloco) {
                    if (s.contains("*/")) emBloco = false;
                    continue;
                }
                if (s.isEmpty() || s.startsWith("//")) continue;
                if (s.startsWith("/*")) {
                    if (!s.contains("*/")) emBloco = true;
                    continue;
                }
                total++;
            }
        }
        return total;
    }

    private static void salvarMetricasJson(
            Path caminho,
            int locTotal,
            int nAmostras,
            int sampleRate,
            Map<String, Estatistica> metricas
    ) throws Exception {
        if (caminho.getParent() != null) {
            Files.createDirectories(caminho.getParent());
        }
        String javaVer = System.getProperty("java.version", "unknown");
        String jvmName = System.getProperty("java.vm.name", "OpenJDK");

        StringBuilder sb = new StringBuilder();
        sb.append("{\n");
        sb.append(String.format(Locale.US, "  \"paradigma\": \"Orientado a Objetos (Java %s - interface Efeito e RackDeEfeitos)\",\n", javaVer));
        sb.append(String.format(Locale.US, "  \"loc_modulo_completo\": %d,\n", locTotal));
        sb.append(String.format(Locale.US, "  \"amostras_processadas\": %d,\n", nAmostras));
        sb.append(String.format(Locale.US, "  \"sample_rate_hz\": %d,\n", sampleRate));
        sb.append("  \"ambiente\": {\n");
        sb.append(String.format(Locale.US, "    \"java_version\": \"%s\",\n", javaVer));
        sb.append(String.format(Locale.US, "    \"jvm\": \"%s\",\n", jvmName));
        sb.append(String.format(Locale.US, "    \"aquecimentos\": %d\n", AQUECIMENTOS));
        sb.append("  },\n");
        sb.append("  \"tempos_execucao\": {\n");

        int idx = 0;
        int n = metricas.size();
        for (Map.Entry<String, Estatistica> entry : metricas.entrySet()) {
            Estatistica e = entry.getValue();
            String virgula = (++idx < n) ? "," : "";
            sb.append(String.format(
                    Locale.US,
                    "    \"%s\": { \"media_ms\": %.3f, \"desvio_padrao_ms\": %.3f, \"min_ms\": %.3f, \"max_ms\": %.3f, \"rodadas\": %d }%s\n",
                    entry.getKey(), e.mediaMs, e.desvioPadraoMs, e.minMs, e.maxMs, RODADAS, virgula
            ));
        }

        sb.append("  }\n");
        sb.append("}\n");

        Files.writeString(caminho, sb.toString(), StandardCharsets.UTF_8);
    }
}
