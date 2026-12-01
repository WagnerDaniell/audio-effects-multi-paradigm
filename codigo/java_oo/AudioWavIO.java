package java_oo;

import javax.sound.sampled.AudioFileFormat;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;

public class AudioWavIO {

    public static class DadosAudio {
        public final double[] amostras;
        public final AudioFormat formato;

        public DadosAudio(double[] amostras, AudioFormat formato) {
            this.amostras = amostras;
            this.formato = formato;
        }
    }

    public static DadosAudio lerWav(String caminho) throws Exception {
        File arquivo = new File(caminho);
        try (AudioInputStream ais = AudioSystem.getAudioInputStream(arquivo)) {
            AudioFormat formato = ais.getFormat();
            byte[] bytes = ais.readAllBytes();
            int numAmostras = bytes.length / 2; // 16-bit PCM = 2 bytes por amostra
            double[] amostras = new double[numAmostras];

            ByteBuffer buffer = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN);
            for (int i = 0; i < numAmostras; i++) {
                amostras[i] = buffer.getShort() / 32768.0;
            }
            return new DadosAudio(amostras, formato);
        }
    }

    public static void salvarWav(String caminho, double[] amostras, AudioFormat formato) throws Exception {
        File arquivo = new File(caminho);
        File diretorioPai = arquivo.getParentFile();
        if (diretorioPai != null && !diretorioPai.exists()) {
            diretorioPai.mkdirs();
        }

        ByteBuffer buffer = ByteBuffer.allocate(amostras.length * 2).order(ByteOrder.LITTLE_ENDIAN);
        for (double amostra : amostras) {
            long arredondado = Math.round(amostra * 32768.0);
            short pcm = (short) Math.max(-32768L, Math.min(32767L, arredondado));
            buffer.putShort(pcm);
        }

        byte[] bytes = buffer.array();
        try (ByteArrayInputStream bais = new ByteArrayInputStream(bytes);
             AudioInputStream ais = new AudioInputStream(bais, formato, amostras.length)) {
            AudioSystem.write(ais, AudioFileFormat.Type.WAVE, arquivo);
        }
    }
}