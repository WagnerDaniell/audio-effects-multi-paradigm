package java_oo;

public class Delay implements Efeito {
    private final double atrasoMs;
    private final double decaimentoDb;
    private final double decaimentoLinear;
    private final int numEcos;

    public Delay(double atrasoMs, double decaimentoDb, int numEcos) {
        this.atrasoMs = atrasoMs;
        this.decaimentoDb = decaimentoDb;
        this.decaimentoLinear = Math.pow(10.0, decaimentoDb / 20.0);
        this.numEcos = numEcos;
    }

    @Override
    public double[] processar(double[] amostras, float taxaAmostragem) {
        int atrasoAmostras = (int) Math.round((atrasoMs / 1000.0) * taxaAmostragem);
        double[] saida = amostras.clone();

        for (int i = 0; i < amostras.length; i++) {
            double somaEcos = 0.0;
            for (int k = 1; k <= numEcos; k++) {
                int idxAnterior = i - (k * atrasoAmostras);
                if (idxAnterior >= 0) {
                    somaEcos += amostras[idxAnterior] * Math.pow(decaimentoLinear, k);
                }
            }
            double valor = saida[i] + somaEcos;
            saida[i] = Math.max(-1.0, Math.min(1.0, valor));
        }
        return saida;
    }

    @Override
    public String getNome() {
        return String.format("Delay (%.0f ms, %.1f dB, %d ecos)", atrasoMs, decaimentoDb, numEcos);
    }
}