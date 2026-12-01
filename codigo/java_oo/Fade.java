package java_oo;

public class Fade implements Efeito {
    private final double duracaoSegundos;

    public Fade(double duracaoSegundos) {
        this.duracaoSegundos = duracaoSegundos;
    }

    @Override
    public double[] processar(double[] amostras, float taxaAmostragem) {
        double[] saida = amostras.clone();
        int n = saida.length;
        int amostrasFade = Math.min((int) Math.round(duracaoSegundos * taxaAmostragem), n / 2);

        for (int i = 0; i < amostrasFade; i++) {
            double fator = (double) i / amostrasFade;
            saida[i] *= fator;             // Fade In: 0.0 -> ~1.0 (0,0s a 2,0s)
            saida[n - 1 - i] *= fator;     // Fade Out: ~1.0 -> 0.0 (14,0s a 16,0s)
        }
        return saida;
    }

    @Override
    public String getNome() {
        return String.format("Fade In/Out (%.1f s)", duracaoSegundos);
    }
}