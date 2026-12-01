package java_oo;

public class Filtro implements Efeito {
    private final double frequenciaCorte;

    public Filtro(double frequenciaCorte) {
        this.frequenciaCorte = frequenciaCorte;
    }

    @Override
    public double[] processar(double[] amostras, float taxaAmostragem) {
        if (amostras.length == 0) {
            return new double[0];
        }

        double dt = 1.0 / taxaAmostragem;
        double rc = 1.0 / (2.0 * Math.PI * frequenciaCorte);
        double alpha = dt / (rc + dt);

        double[] saida = new double[amostras.length];
        saida[0] = alpha * amostras[0];

        for (int i = 1; i < amostras.length; i++) {
            saida[i] = saida[i - 1] + alpha * (amostras[i] - saida[i - 1]);
        }
        return saida;
    }

    @Override
    public String getNome() {
        return String.format("Filtro Passa-Baixas RC (%.0f Hz)", frequenciaCorte);
    }
}