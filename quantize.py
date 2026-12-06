import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
from huggingface_hub import HfApi, hf_hub_download
from onnxruntime.quantization import QuantType, quantize_dynamic

load_dotenv()

REPO_ID = "oi0xd/rag-embed-onnx"
HF_TOKEN = os.getenv("HF_TOKEN", "")
OUTPUT_FILE = "model_int8.onnx"


def main():
    if not HF_TOKEN:
        raise ValueError("HF_TOKEN is not set. Please set it in .env or environment variables.")

    print(f"Downloading model.onnx from {REPO_ID}...")
    model_path = hf_hub_download(repo_id=REPO_ID, filename="model.onnx", token=HF_TOKEN)
    print(f"Downloaded to: {model_path}")

    print(f"Quantizing model to INT8 -> {OUTPUT_FILE}...")
    quantize_dynamic(
        model_input=model_path,
        model_output=OUTPUT_FILE,
        weight_type=QuantType.QUInt8,
    )

    size_mb = os.path.getsize(OUTPUT_FILE) / (1024 * 1024)
    print(f"Quantization complete! File size: {size_mb:.2f} MB")

    print(f"Uploading {OUTPUT_FILE} to {REPO_ID}...")
    api = HfApi(token=HF_TOKEN)
    api.upload_file(
        path_or_fileobj=OUTPUT_FILE,
        path_in_repo=OUTPUT_FILE,
        repo_id=REPO_ID,
        repo_type="model",
        token=HF_TOKEN,
    )
    print(f"Successfully uploaded {OUTPUT_FILE} to {REPO_ID}!")


if __name__ == "__main__":
    main()
