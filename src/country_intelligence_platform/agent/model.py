"""Local Qwen inference using Hugging Face Transformers"""
import os
import torch
from dotenv import load_dotenv
from transformers import AutoModelForCausalLM, AutoTokenizer

load_dotenv()

MODEL_NAME = "Qwen/Qwen2.5-3B-Instruct"
SYSTEM_PROMPT = (
    "You are an intelligent travel assistant. "
    "Provide clear, accurate and concise answers."
)

_tokenizer = None
_model = None
_device = None

def load_model():
    """Load Qwen once and reuse it across requests."""
    global _tokenizer, _model, _device

    if _model is not None:
        return _tokenizer, _model, _device
    if torch.cuda.is_available():
        _device = "cuda"
    elif (
        hasattr(torch.backends, "mps")
        and torch.backends.mps.is_available()
    ):
        _device = "mps"
    else:
        _device = "cpu"

    dtype = (
        torch.float16
        if _device in ("cuda", "mps")
        else torch.float32
    )
    print(f"Loading {MODEL_NAME} on {_device}...")
    _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, token=os.getenv("HF_TOKEN"))

    _model = AutoModelForCausalLM.from_pretrained(MODEL_NAME, dtype=dtype,).to(_device)
    _model.eval()

    return _tokenizer, _model, _device


def generate_response(messages: list) -> str:
    """Generate a response from a conversation history."""
    tokenizer, model, device = load_model()
    chat_messages = []
    for message in messages:
        role_mapping = {
            "system": "system",
            "human": "user",
            "ai": "assistant",
        }
        role = role_mapping.get(message.type)
        if role is None:
            raise ValueError(f"Unsupported message type: {message.type}")

        if not isinstance(message.content, str):
            raise TypeError("Message content must be a string.")

        chat_messages.append({
            "role": role,
            "content": message.content,
        })

    if not any(
        message["role"] == "system"
        for message in chat_messages
    ):
        chat_messages.insert(0, {
            "role": "system",
            "content": SYSTEM_PROMPT,
        })

    inputs = tokenizer.apply_chat_template(
        chat_messages,
        tokenize=True,
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    ).to(device)

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=256,
            do_sample=False,
        )

    generated_tokens = outputs[0][
        inputs["input_ids"].shape[-1]:
    ]

    return tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True,
    ).strip()
