# Fluxograma — Gravador de Áudio & Codificação MP3 Client-Side

> Gerado pelo **Reversa Archaeologist** em 2026-12-15  
> Confiança: 🟢 CONFIRMADO (`frontend/src/components/pedidos/GravadorAudio.tsx:12-409`, `frontend/src/utils/mp3Encoder.ts:6-108`)

```mermaid
flowchart TD
    A["Usuário clica em Gravar Áudio (GravadorAudio)"] --> B["navigator.mediaDevices.getUserMedia(audio)"]
    B -->|"Permissão negada / sem mic"| C["Exibe erroMicrofone e limpa recursos"]
    B -->|"Stream obtido"| D["AudioContext + AnalyserNode (fftSize=64) -> Medidor de Volume"]
    D --> E["Seleciona codec MediaRecorder (webm/opus -> webm -> ogg -> mp4)"]
    E --> F["Coleta chunks a cada 100ms até limite de 600s"]
    F -->|"Finalizar gravação"| G["Monta Blob e chama createMp3FileFromBlob(blob)"]
    G --> H["convertBlobToMp3: AudioContext.decodeAudioData(arrayBuffer)"]
    H -->|"Sucesso"| I["encodeAudioBufferToMp3: convertFloat32ToInt16 + Mp3Encoder (1152 amostras, 128 kbps)"]
    I --> J["Gera File gravacao_pedido_YYYY-MM-DD_HH-mm-ss.mp3"]
    H -->|"Falha na decodificação/LameJS"| K["Fallback: encapsula Blob original com type audio/mp3"]
    K --> J
    J --> L["Callback onAudioGravado(arquivoMp3) para NovoPedidoModal"]
```
