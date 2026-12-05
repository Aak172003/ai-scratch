# `to_dict()` kyun chahiye?

Short answer: `MessageItem` aapka **andar ka format** hai, aur API ko **bahar ka format** chahiye. `to_dict()` dono ke beech ka translator hai.

## Dono format alag hain

**Aapka `MessageItem`** (andar, aapke liye):

```python
MessageItem(role="user", content="hi", token_count=2)
```

**API ko ye chahiye** (bahar, model ke liye):

```python
{"role": "user", "content": "hi"}
```

Farak ye hai:

1. **`token_count` API ka field nahi hai.** Ye sirf aap apne hisaab se ginti ke liye rakhte ho (context window manage karne ke liye). Agar ye extra field API ko bhejoge, toh kai providers `400 Bad Request` ya "unknown field" error de dete hain. Dusre bas ignore kar dete hain, par bharosa nahi kar sakte.
2. **Dataclass object API ko bheja hi nahi ja sakta.** `client.chat.completions.create(messages=...)` ko plain `dict` chahiye. `MessageItem(...)` object ko wo JSON mein convert nahi kar paayega, aur error aayega.

## Dono ko alag kyun rakhte hain?

Ek hi list mein sab kuch rakhna aasan lagta hai, par alag rakhne ke fayde hain:

- Andar aap `token_count` jaisa extra data (aage chalke timestamp, id, tool call info) rakh sakte ho, bina API ko disturb kiye.
- API ka format badle toh sirf `to_dict()` badalna padega, poora code nahi.

## Aapke code mein flow

```
add_user_message()      ->  MessageItem banta hai, _messages mein jaata hai
        |
get_messages()          ->  har item pe to_dict() chalta hai
        |
[{"role": "system", ...}, {"role": "user", ...}, ...]   ->  client.chat_completion()
```

Yaani jab aap `get_messages()` call karte ho, tab `token_count` hat jaata hai aur sirf `role` aur `content` jaate hain.

Ek chhoti baat: [context/manager.py](context/manager.py) mein `get_messages()` abhi adhoora dikh raha hai, kyunki uske end mein `return messages` nahi hai. Wo return add karna padega, warna ye `None` dega.