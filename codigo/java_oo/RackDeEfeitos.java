package java_oo;

import java.util.ArrayList;
import java.util.List;

public class RackDeEfeitos implements Efeito {
    private final List<Efeito> efeitos = new ArrayList<>();

    public RackDeEfeitos adicionar(Efeito efeito) {
        efeitos.add(efeito);
        return this;
    }

    @Override
    public double[] processar(double[] amostras, float taxaAmostragem) {
        double[] sinalAtual = amostras.clone();
        for (Efeito efeito : efeitos) {
            sinalAtual = efeito.processar(sinalAtual, taxaAmostragem);
        }
        return sinalAtual;
    }

    @Override
    public String getNome() {
        return "Rack de Efeitos (" + efeitos.size() + " efeitos em cadeia)";
    }
}