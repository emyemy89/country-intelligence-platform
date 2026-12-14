"""
Extract clean, structured text from Wikivoyage HTML.
Chunking logic, sentence transformers.
"""

import os
import re
from dotenv import load_dotenv
from transformers import AutoTokenizer
from bs4 import BeautifulSoup, Tag

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
MAX_TOKENS = 220
OVERLAP_TOKENS = 30

load_dotenv()

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, token=os.getenv("HF_TOKEN"),)

def extract_sections(html: str) -> list[dict]:
    """Extract article sections while preserving their headings."""
    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("div.mw-parser-output")

    if content is None:
        raise ValueError("Could not find Wikivoyage article content.")

    sections = []
    current_section = "Introduction"
    current_parent = None
    current_text = []

    # Some elements that do not contribute useful travel information.
    unwanted_selectors = [
        ".mw-editsection",
        ".reference",
        ".mw-references-wrap",
        ".navbox",
        ".metadata",
        ".ambox",
        ".toc",
        ".catlinks",
        ".mw-jump-link",
        ".thumb",
        ".thumbcaption",
        "figure",
        ".gallery",
        ".mapframe",
        ".geo",
        ".geo-dec",
        ".geo-default",
        ".geo-nondefault",
        ".latitude",
        ".longitude",
        ".coordinates",
        "script",
        "style",
    ]

    def save_section():
        text = " ".join(current_text).strip()
        if text:
            sections.append({
                "section_title": current_section,
                "text": text,
            })
    for element in content.children:
        if not isinstance(element, Tag):
            continue
        # Wikivoyage headings may be wrapped in div.mw-heading.
        heading = (
            element
            if element.name in {"h2", "h3", "h4", "h5", "h6"}
            else element.find(["h2", "h3", "h4", "h5", "h6"])
        )
        if heading:
            save_section()
            level = int(heading.name[1])
            heading_title = heading.get_text(" ", strip=True)
            if level == 2:
                current_parent = heading_title
                current_section = heading_title
            elif level == 3 and current_parent:
                current_section = f"{current_parent} > {heading_title}"
            else:
                current_section = heading_title
            current_text = []
            continue

        # Work on a copy so the original HTML remains untouched.
        block = BeautifulSoup(str(element), "html.parser")
        for selector in unwanted_selectors:
            for unwanted in block.select(selector):
                unwanted.decompose()
        text = block.get_text(" ", strip=True)
        if text:
            current_text.append(text)
    save_section()

    return sections


def chunk_sections(sections: list[dict], max_tokens: int = MAX_TOKENS, overlap_tokens: int = OVERLAP_TOKENS,
) -> list[dict]:
    chunks = []
    for section in sections:
        sentences = re.split(
            r"(?<=[.!?])\s+",
            section["text"],
        )
        current_tokens = []
        def save_chunk():
            if not current_tokens:
                return
            chunks.append({
                "section_title": section["section_title"],
                "text": tokenizer.decode(
                    current_tokens,
                    skip_special_tokens=True,
                ).strip(),
            })
        for sentence in sentences:
            sentence_tokens = tokenizer.encode(sentence, add_special_tokens=False,)
            # Split exceptionally long sentences.
            if len(sentence_tokens) > max_tokens:
                if current_tokens:
                    save_chunk()
                    current_tokens = current_tokens[-overlap_tokens:]
                for start in range(0, len(sentence_tokens), max_tokens - overlap_tokens):
                    part = sentence_tokens[start:start + max_tokens]
                    chunks.append({
                        "section_title": section["section_title"],
                        "text": tokenizer.decode(part, skip_special_tokens=True,
                        ).strip(),
                    })
                current_tokens = []
                continue

            if len(current_tokens) + len(sentence_tokens) > max_tokens:
                save_chunk()
                current_tokens = current_tokens[-overlap_tokens:]
            current_tokens.extend(sentence_tokens)
        save_chunk()

    return chunks


def validate_chunks(chunks: list[dict]) -> None:
    for index, chunk in enumerate(chunks):
        text = chunk["text"].strip()
        token_count = len(tokenizer.encode(text, add_special_tokens=True))

        if not text:
            raise ValueError(f"Chunk {index} is empty.")

        if token_count > 256:
            raise ValueError(
                f"Chunk {index} exceeds the model limit: "
                f"{token_count} tokens."
            )

