# tiktoken kyun chahiye?

**tiktoken** ek library hai jo text ke **tokens ginti** karti hai, aapke computer pe hi, bina API call ke.

## Token kya hota hai?

Model words nahi, tokens padhta hai. Ek token kabhi poora word hota hai, kabhi word ka tukda.

```
"Hello world"        -> 2 tokens
"unbelievable"       -> 3 tokens ("un", "believ", "able")
```

Mota andaza: English mein 1 token ≈ 4 characters ya ¾ word.

## Aapke project ko iski zaroorat kyun hai

Har model ki ek **context window** hoti hai, yaani ek baar mein kitne tokens (system prompt + poori chat history + naya message) wo le sakta hai. Limit paar hui toh API error deti hai, ya purani baatein bhool jaata hai.

`ContextManager` poori conversation `_messages` list mein jama karta hai. Jaise-jaise chat lambi hogi, ye list badhegi. Isliye aapko pata hona chahiye:

1. **Abhi kitne tokens ho gaye?** Isi ke liye `MessageItem` mein `token_count` field hai.
2. **Limit ke kareeb hain ya nahi?** Agar haan, toh purane messages hata do ya unka summary bana do (pruning/compaction).
3. **Cost kitni aayegi?** Paid models token ke hisaab se paise lete hain.

## Sirf API ka `usage` kyun kaafi nahi?

Aapke code mein `TokenUsage` pehle se response se aata hai. Par wo **call ke baad** milta hai. Aapko **call se pehle** jaanna hai ki ye message bhejna safe hai ya nahi, aur wo tiktoken se local mein ginke pata chalta hai.

## Ek zaroori baat

tiktoken **OpenAI ka tokenizer** hai. Aap OpenRouter ke through `nvidia/nemotron...` jaisa dusra model use kar rahe ho, jiska tokenizer alag hota hai. Isliye tiktoken ki ginti **andaze jaisi** hogi, bilkul sahi nahi. Kaafi cases mein ye kaafi paas hoti hai, isliye limit se thoda margin chhodna theek rehta hai (jaise 80-90% pe pruning shuru karna).

## Use kaise hota hai

```python
import tiktoken

encoding = tiktoken.get_encoding("cl100k_base")
tokens = len(encoding.encode("Hello world"))   # 2
```

Install: `pip install tiktoken`.

Ek chhoti baat aapke naye code ke baare mein: `add_user_message` mein `MessageItem(role="user")` ban raha hai, par `content` required field hai, isliye ye `TypeError` dega. Wahan `content=content` aur `token_count=...` pass karna padega. Chaho toh main tiktoken wala token counting ka helper bana dun.