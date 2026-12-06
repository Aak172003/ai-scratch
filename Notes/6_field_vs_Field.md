# `field` (dataclass) vs `Field` (pydantic)

Dono ka naam milta-julta hai, par kaam alag hai. Dono "ek field ko extra settings dene" ke liye hain, par alag libraries ke liye aur alag maqsad se.

## Quick comparison

| | `field` (dataclasses) | `Field` (pydantic) |
|---|---|---|
| Import | `from dataclasses import field` | `from pydantic import Field` |
| Kis ke saath | `@dataclass` class | `BaseModel` class |
| Mukhya kaam | Default value dena (khaaskar mutable) | Default, validation aur description (schema ke liye) |
| Validation | Nahi karta | Karta hai (`ge`, `le`, `min_length`...) |
| JSON schema | Nahi | Haan (`description` schema mein jaata hai) |

## 1. `field` (dataclass): mainly default ke liye

`tools/base.py` mein:

```python
@dataclass
class ToolResult:
    success: bool
    output: str
    metadata: dict[str, Any] = field(default_factory=dict)
```

Yahan `field(default_factory=dict)` isliye hai kyunki dataclass mein `= {}` seedha likhna **allowed nahi** hai. Wo sab objects ke beech ek hi dict share kar deta. `default_factory` har naye object ko apna naya dict deta hai.

Ye **sirf structure** deta hai. Koi check nahi karta: `ToolResult(success="haan", output=5)` bhi chal jaata hai.

## 2. `Field` (pydantic): validation aur schema ke liye

`tools/builtin/read_file.py` mein:

```python
class ReadFileParameters(BaseModel):
    path: str = Field()
```

Pydantic mein `Field` se rules aur description de sakte ho:

```python
class ReadFileParameters(BaseModel):
    path: str = Field(description="Path of the file to read")
    limit: int = Field(default=10, ge=1, le=1000, description="Max lines to read")
```

- `ge=1, le=1000`: value 1 se 1000 ke beech honi chahiye, warna `ValidationError`.
- `description`: ye text JSON schema mein jaata hai, aur wahi LLM ko dikhta hai ki ye parameter kya hai.

## 3. Dono ek saath compare

```python
# dataclass: sirf default ke liye, koi check nahi
metadata: dict[str, Any] = field(default_factory=dict)

# pydantic: rules aur description ke liye, check hota hai
limit: int = Field(default=10, ge=1, le=1000, description="Max lines to read")
```

Dataclass ka `field` Python ko batata hai "ye default kaise banana hai". Pydantic ka `Field` batata hai "ye value kaisi honi chahiye aur LLM ko ye kya dikhana hai".

## 4. Is project mein kahan kaun sa

- **`field`**: apne internal data classes ke liye (`ToolResult`, `ToolInvocation`). Bas data rakhna hai.
- **`Field`**: tools ke parameters ke liye. Model jo arguments bhejta hai, unhe validate karna hai (`validate_params`), aur LLM ko schema dikhana hai (`to_openai_schema`).

## 5. Ek zaroori baat

`ReadFileParameters` mein `path: str = Field()` hai, yaani `Field` ko kuch diya hi nahi. Isliye ye abhi `path: str` jaisa hi hai. `to_openai_schema` mein `description` jaata hi nahi, toh LLM ko pata nahi chalega ki `path` kya hai.

`Field(description="...")` likhoge, tab LLM ko hint milega ki kya bhejna hai.

## Ek line mein

**`field` = dataclass mein default banane ka tareeka. `Field` = pydantic mein default, rules aur LLM ke liye description dene ka tareeka.**
