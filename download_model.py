import os
import urllib.request
import zipfile

MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-it-0.22.zip"
DEST_DIR = "assets/vosk-it"


async def download_model():
    if not os.path.exists(DEST_DIR):
        print("Download del modello vosk")
        os.makedirs("assets", exist_ok=True)
        zip_path = "assets/vosk-it.zip"
        urllib.request.urlretrieve(MODEL_URL, zip_path)

        print("Estrazione del modello")
        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall("assets")

        os.rename("assets/vosk-model-small-it-0.22", DEST_DIR)
        os.remove(zip_path)

        print("Modello italiano salvato in: ", DEST_DIR)
