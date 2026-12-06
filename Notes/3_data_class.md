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

---

# Dataclass: poori explanation

## 1. Problem jo dataclass solve karta hai

Maan lo aapko ek "data ka dabba" chahiye, jisme sirf kuch values rakhni hain. Normal class mein ye sab khud likhna padta hai:

```python
class TokenUsage:
    def __init__(self, prompt_tokens=0, completion_tokens=0):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens

    def __repr__(self):
        return f"TokenUsage(prompt_tokens={self.prompt_tokens}, completion_tokens={self.completion_tokens})"

    def __eq__(self, other):
        return (self.prompt_tokens, self.completion_tokens) == (
            other.prompt_tokens,
            other.completion_tokens,
        )
```

Har field 3 jagah likhna padta hai (init, repr, eq). Field badhte hain toh code bhi lamba hota jaata hai, aur kuch update karna bhool gaye toh bug aata hai.

**Dataclass ye boilerplate khud likh deta hai:**

```python
from dataclasses import dataclass

@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
```

## 2. `@dataclass` kya-kya banata hai

| Method | Kaam | Example |
|---|---|---|
| `__init__` | Constructor | `TokenUsage(5, 10)` |
| `__repr__` | Print ka sundar format | `TokenUsage(prompt_tokens=5, completion_tokens=10)` |
| `__eq__` | Do objects ko value se compare karna | `TokenUsage(5, 10) == TokenUsage(5, 10)` ka jawab `True` |

Normal class mein `==` check karta hai ki object **wahi ek hi** hai ya nahi. Dataclass mein check hota hai ki **values same** hain ya nahi.

```python
a = TokenUsage(5, 10)
b = TokenUsage(5, 10)
print(a == b)    # True (dataclass). Normal class mein False hota.
print(a)         # TokenUsage(prompt_tokens=5, completion_tokens=10)
```

## 3. Type hints zaroori hain

Dataclass **annotation** (`: int`) dekhke pehchanta hai ki kaun si cheez field hai.

```python
@dataclass
class A:
    x: int = 0      # field hai
    y = 0           # field NAHI hai (annotation nahi), sirf class variable
```

Python run time pe type check nahi karta, isliye `A(x="hello")` bhi chal jaata hai. Type hint sirf pehchaan aur editor ki madad ke liye hai.

## 4. Default values

```python
@dataclass
class ToolResult:
    success: bool              # default nahi: banate waqt dena zaroori
    output: str                # default nahi: dena zaroori
    error: str | None = None   # default hai: dena optional
```

**Rule:** default wale fields hamesha bina default wale fields ke **baad** aane chahiye, warna `TypeError` aata hai.

## 5. `field(default_factory=...)`: list/dict ke liye

Ye dataclass ka sabse common jaal hai:

```python
@dataclass
class ToolResult:
    metadata: dict = {}          # ERROR: ValueError, mutable default allowed nahi
```

Wajah: agar ek hi `{}` sab objects ke beech share ho, toh ek object ne usme kuch daala toh baaki sab mein bhi dikhta. Isliye Python dataclass mein ye block kar deta hai.

```python
from dataclasses import dataclass, field

@dataclass
class ToolResult:
    metadata: dict = field(default_factory=dict)   # har object ko apna naya dict
```

`default_factory=dict` ka matlab: "har naya object banate waqt `dict()` chalao aur naya khali dict do."

## 6. Dataclass ke andar methods bhi likh sakte ho

Dataclass sirf data tak seemit nahi hai. `client/response.py` mein:

```python
@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0

    def __add__(self, other: TokenUsage):      # + operator ka matlab badal diya
        return TokenUsage(
            prompt_tokens=self.prompt_tokens + other.prompt_tokens,
            completion_tokens=self.completion_tokens + other.completion_tokens,
        )


@dataclass
class TextDelta:
    content: str

    def __str__(self):                          # print karne par sirf text dikhe
        return self.content
```

Isse `usage1 + usage2` likhne par dono ke tokens jud jaate hain, aur `str(TextDelta("hi"))` sirf `hi` deta hai.

## 7. Kuch useful options

```python
@dataclass(frozen=True)        # bana ke badal nahi sakte (immutable)
class Point:
    x: int
    y: int

p = Point(1, 2)
p.x = 5     # FrozenInstanceError
```

- `frozen=True`: object badla nahi ja sakta. Kaam aata hai jab data ko safe rakhna ho.
- `order=True`: `<`, `>` se compare kar sakte ho.
- `slots=True`: thodi kam memory leta hai.

## 8. Dataclass vs baaki options

| | Normal dict | Normal class | **Dataclass** | **Pydantic BaseModel** |
|---|---|---|---|---|
| Fields ka naam fixed | Nahi | Haan | Haan | Haan |
| Boilerplate | Kam | **Bahut** | Kam | Kam |
| Typo pakadna | Nahi (`d["tokns"]`) | Haan | Haan | Haan |
| **Type validation** | Nahi | Nahi | **Nahi** | **Haan** |
| JSON schema | Nahi | Nahi | Nahi | Haan |

**Thumb rule:**

- **Dataclass:** apna andar ka data, jisme bharosa hai ki sahi values aayengi (`ToolResult`, `StreamEvent`).
- **Pydantic:** bahar se aane wala data, jise check karna hai (jaise LLM ke bheje tool parameters, API input).

## 9. `field` (dataclass) vs `Field` (pydantic)

Dono ka naam milta-julta hai, par kaam alag hai.

| | `field` (dataclasses) | `Field` (pydantic) |
|---|---|---|
| Import | `from dataclasses import field` | `from pydantic import Field` |
| Kis ke saath | `@dataclass` class | `BaseModel` class |
| Mukhya kaam | Default value dena (khaaskar mutable) | Default, validation aur description (schema ke liye) |
| Validation | Nahi karta | Karta hai (`ge`, `le`, `min_length`...) |
| JSON schema | Nahi | Haan (`description` schema mein jaata hai) |

```python
# dataclass: sirf default ke liye
metadata: dict[str, Any] = field(default_factory=dict)

# pydantic: rules aur description ke liye
limit: int = Field(default=10, ge=1, le=1000, description="Max lines to read")
```

`Field(description=...)` ka text JSON schema mein jaata hai, aur wahi LLM ko dikhta hai ki ye parameter kya hai.

## 10. Is project mein kahan use hua

| Dataclass | File | Kaam |
|---|---|---|
| `TextDelta` | `client/response.py` | Text ka ek chunk |
| `TokenUsage` | `client/response.py` | Token ginti |
| `StreamEvent` | `client/response.py` | Stream ka ek event |
| `AgentEvent` | `agent/events.py` | Agent ka event |
| `MessageItem` | `context/manager.py` | Context ka ek message |
| `ToolInvocation`, `ToolConfirmation`, `ToolResult` | `tools/base.py` | Tool call ka data |

## 11. Ek line mein

**Dataclass = "data rakhne wali class, jiska constructor, print format aur compare Python khud likh deta hai."** Ye validation nahi karta; wo kaam pydantic ka hai.
