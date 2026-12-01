package java_oo;

public class Ganho implements Efeito {
    private final double ganhoDb;
    private final double fatorLinear;

    public Ganho(double ganhoDb) {
        this.ganhoDb = ganhoDb;
        this.fatorLinear = Math.pow(10.0, ganhoDb / 20.0);
    }

    @Override
    public double[] processar(double[] amostras, float taxaAmostragem) {
        double[] saida = new double[amostras.length];
        for (int i = 0; i < amostras.length; i++) {
            double valor = amostras[i] * fatorLinear;
            saida[i] = Math.max(-1.0, Math.min(1.0, valor));
        }
        return saida;
    }

    @Override
    public String getNome() {
        return String.format("Ganho (%.1f dB)", ganhoDb);
    }
}