package java_oo;

public interface Efeito {
    /**
     * Aplica o efeito sobre um buffer de amostras normalizadas em [-1.0, 1.0].
     * Retorna um novo array para preservar o sinal original entre execuções.
     */
    double[] processar(double[] amostras, float taxaAmostragem);

    String getNome();
}