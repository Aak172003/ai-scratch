# Enum aur Dataclass

Source file: `client/response.py`

## Enum kya hai?

**Enum** = "fixed options ki list". Ye pehle se tay karta hai ki ek cheez sirf inhi kuch values mein se ek ho sakti hai.

```python
class StreamEventType(str, Enum):
    TEXT_DELTA = "text_delta"
    MESSAGE_COMPLETE = "message_complete"
    ERROR = "error"
```

Matlab: ek stream event sirf teen type ka ho sakta hai, text ka chunk, message khatam, ya error.

**Traffic signal example:** signal sirf RED, YELLOW ya GREEN ho sakta hai. Koi "PURPLE" nahi ho sakta. Enum yahi rule code mein lagata hai.

### Enum kyun, plain string kyun nahi?

```python
# Plain string: typo ho jaye toh koi error nahi, bas code chupchap galat chalega
if event.type == "text_delat":  # typo, kabhi True nahi hoga

# Enum: typo hoga toh turant error aayega, aur editor autocomplete bhi dega
if event.type == StreamEventType.TEXT_DELTA:
```

### `(str, Enum)` ka matlab

Class `str` se bhi inherit karti hai, isliye `StreamEventType.ERROR == "error"` bhi `True` hota hai. Print karte ya JSON banate waqt ye normal string jaisa behave karta hai.

## Dataclass kya hai?

**Dataclass** = "sirf data rakhne wali class, bina boilerplate ke". `@dataclass` lagate hi Python ye cheezein khud likh deta hai:

- `__init__` (constructor)
- `__repr__` (print ka format)
- `__eq__` (do objects ko compare karna)

### Bina dataclass ke (lamba code)

```python
class TokenUsage:
    def __init__(self, prompt_tokens=0, completion_tokens=0, total_tokens=0, cached_tokens=0):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens
        self.total_tokens = total_tokens
        self.cached_tokens = cached_tokens
```

### Dataclass ke saath (chhota code)

```python
@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cached_tokens: int = 0
```

Dono ek jaisa kaam karte hain, par dusra bahut chhota hai.

### Print bhi sundar aata hai

Ye format dataclass ne khud banaya, aapne kuch likha nahi:

```text
TokenUsage(prompt_tokens=22, completion_tokens=183, total_tokens=205, cached_tokens=0)
```

## Dono ek saath kaise kaam karte hain

`StreamEvent` ek dataclass hai, aur uska `type` field enum se aata hai:

```python
@dataclass
class StreamEvent:
    type: StreamEventType          # enum: kis qism ka event hai
    text_delta: TextDelta | None   # dataclass: agar text hai toh uska chunk
    error: str | None
    finish_reason: str | None
    usage: TokenUsage | None       # dataclass: token ginti
```

Yaani **dataclass = dabba** (data ka structure), aur **enum = us dabbe ke andar ek field ke liye allowed labels**.

## Quick comparison

| | Enum | Dataclass |
|---|---|---|
| Kaam | Fixed options ki list | Data ka structure |
| Example | `StreamEventType.ERROR` | `TokenUsage(prompt_tokens=22, ...)` |
| Kab use karein | Jab value sirf kuch options mein se ho | Jab related values ko ek saath rakhna ho |
