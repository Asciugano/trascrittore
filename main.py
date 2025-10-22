import argparse
import json
import wave
from pydub import AudioSegment
from vosk import Model, KaldiRecognizer
import os
import asyncio

import download_model


def convert_to_wav(file_path: str) -> str:
    audio = AudioSegment.from_file(file_path)
    audio = audio.set_channels(1).set_frame_rate(16000)
    wav_path = os.path.splitext(file_path)[0] + "_converted.wav"
    audio.export(wav_path, format="wav")

    return wav_path


async def transcribe_audio(file_path: str) -> str:
    if not os.path.exists(os.path.join("assets", "vosk-it")):
        await download_model.download_model()
    model_path = os.path.join("assets", "vosk-it")
    model = Model(model_path)
    recoglizer = KaldiRecognizer(model, 16000)

    if not file_path.lower().endswith(".wav"):
        print("convertito in wav")
        file_path = convert_to_wav(file_path)

    wf = wave.open(file_path, "rb")

    if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getframerate() != 16000:
        raise ValueError("Il tuo file deve essere mono, 16kHz e 16-bit PCM")

    results = []
    while True:
        data = wf.readframes(4000)
        if len(data) == 0:
            break
        if recoglizer.AcceptWaveform(data):
            results.append(json.loads(recoglizer.Result()))

    results.append(json.loads(recoglizer.FinalResult()))

    transcipr = " ".join([r.get("text", "") for r in results])
    return transcipr


async def main():
    parser = argparse.ArgumentParser(description="Trascrittore vocale")
    parser.add_argument(
        "input",
        help="Percorso del file audiuo a trascrivere (es: memo.m4a",
    )
    parser.add_argument(
        "-o",
        "--output",
        help="Percorso del file di testo di output (es: results/memo.txt)",
        default=None,
    )
    args = parser.parse_args()
    input_path = args.input
    output_path = args.output
    if not os.path.isfile(input_path):
        raise Exception("file inesistente", input_path)
    else:
        print("Sto trascrivendo")
        text = await transcribe_audio(input_path)

    if output_path is None:
        os.makedirs("results", exist_ok=True)
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        output_path = os.path.join("results", f"{base_name}.txt")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w") as f:
        f.write(text)

    print(f"Risultato salvato in: {output_path}")


if __name__ == "__main__":
    asyncio.run(main())
