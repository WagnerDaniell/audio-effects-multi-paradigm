package java_oo;

public class Main {
    private static final String INPUT_PATH = "audios/original/audio_original.wav";
    private static final String OUTPUT_DIR = "audios/oo/";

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
            System.out.printf("Entrada: %s | Amostras: %d | Taxa: %.0f Hz%n%n",
                    INPUT_PATH, audio.amostras.length, fs);

            executarEExportar(ganho, audio, fs, OUTPUT_DIR + "oo_ganho.wav");
            executarEExportar(fade, audio, fs, OUTPUT_DIR + "oo_fade.wav");
            executarEExportar(delay, audio, fs, OUTPUT_DIR + "oo_delay.wav");
            executarEExportar(filtro, audio, fs, OUTPUT_DIR + "oo_filtro.wav");
            executarEExportar(rack, audio, fs, OUTPUT_DIR + "oo_cadeia.wav");

        } catch (Exception e) {
            System.err.println("Erro ao processar áudio: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static void executarEExportar(Efeito efeito, AudioWavIO.DadosAudio audio, float fs, String destino) throws Exception {
        long inicio = System.nanoTime();
        double[] resultado = efeito.processar(audio.amostras, fs);
        long fim = System.nanoTime();

        double tempoMs = (fim - inicio) / 1_000_000.0;
        AudioWavIO.salvarWav(destino, resultado, audio.formato);

        System.out.printf("[Java OO] %-42s | Tempo: %8.3f ms | Arquivo: %s%n",
                efeito.getNome(), tempoMs, destino);
    }
}