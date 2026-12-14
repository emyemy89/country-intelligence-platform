"""Run embedding generation for wikivoyage chunks"""
from pathlib import Path
from country_intelligence_platform.processing.embeddings import generate_embeddings

def main():
    root = Path(__file__).resolve().parents[2]
    input_file = root / "data" / "processed" / "wikivoyage_chunks.jsonl"
    output_file = root / "data" / "processed" / "wikivoyage_embeddings.jsonl"
    generate_embeddings(input_file, output_file)


if __name__ == "__main__":
    main()