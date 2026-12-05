from collections.abc import Callable

import tiktoken


def get_tokenizer(model: str) -> Callable[[str], list[int]]:
    try:
        # First we try the specific model for tokenization. If that doesn't work
        # or isn't present, we fall back to the GPT encoding (cl100k_base)
        # to do the same.
        encoding = tiktoken.encoding_for_model(model)
        return encoding.encode
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
        return encoding.encode


def count_tokens(text: str, model: str) -> int:
    tokenizer = get_tokenizer(model)

    if tokenizer:
        return len(tokenizer(text))

    return estimate_tokens(text)


def estimate_tokens(text: str) -> int:
    # Standard: English mein 1 token ≈ 4 characters ya ¾ word.
    return max(1, len(text) // 4)
