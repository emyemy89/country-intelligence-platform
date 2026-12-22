import os
import torch
from dotenv import load_dotenv
from transformers import AutoTokenizer, AutoModelForCausalLM

load_dotenv()

MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"


def get_device():
    if torch.cuda.is_available():
        return "cuda"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def main():
    device = get_device()
    print(f"Using device: {device}")

    print("Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, token=os.getenv("HF_TOKEN"),)

    print("Loading model...")
    dtype = torch.float16 if device in ("cuda", "mps") else torch.float32

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        dtype=dtype,
    ).to(device)

    model.eval()

    messages = [
        {
            "role": "system",
            "content": "You are a helpful travel assistant. "
                       "Give accurate, concise answers."
        },
        {
            "role": "user",
            "content": "Explain the difference between weather "
                       "and climate in three sentences."
        },
    ]

    inputs = tokenizer.apply_chat_template(
        messages,
        add_generation_prompt=True,
        tokenize=True,
        return_tensors="pt",
        return_dict=True,
    ).to(device)

    print("Generating response...")

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=150,
            do_sample=False,
        )
        generated_tokens = outputs[0][inputs["input_ids"].shape[-1]:]

    response = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True,
    )

    print("\nQwen response:")
    print(response)


if __name__ == "__main__":
    main()
