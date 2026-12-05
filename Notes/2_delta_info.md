**Delta** ka matlab hai "change" ya "naya hissa". Yahan ka matlab: model ke jawab ka wo chhota naya tukda jo abhi-abhi aaya, poora jawab nahi.

**Chai wala example (pehle jaisa)**
Maan lo model ka poora jawab hai `"Hey! I'm doing well"`. Streaming mein wo ek saath nahi aata, tukdon mein aata hai:

| Chunk number | Delta (naya hissa) | Ab tak ka total |
|---|---|---|
| 1 | `"Hey!"` | `"Hey!"` |
| 2 | `" I'm"` | `"Hey! I'm"` |
| 3 | `" doing"` | `"Hey! I'm doing"` |
| 4 | `" well"` | `"Hey! I'm doing well"` |

Har row ka "Delta" column wahi hai jo `TextDelta` mein aata hai. Ye pichle chunk ke baad ka sirf naya hissa hota hai.

**Aapke code mein**
- `TextDelta(content="...")` ([client/response.py](client/response.py)) ek chunk ka text rakhta hai.
- `StreamEventType.TEXT_DELTA` ka matlab hai "ye event ek naya chunk hai".
- `stream_assistant_delta(content)` ([ui/tui.py](ui/tui.py)) us chunk ko turant screen pe print karta hai, bina newline ke (`end=""`). Isliye words ek ke baad ek jud ke dikhte hain, jaise ChatGPT mein.
- `response_text += content` ([agent/agent.py](agent/agent.py)) har delta ko jod ke poora jawab banata hai.

**Delta aur Complete ka fark**
- `TEXT_DELTA`: ek chhota tukda, jawab ban rahe hone ke dauran.
- `TEXT_COMPLETE`: poora jawab ek saath, jab sab delta aa chuke hon.

Ye naam OpenAI jaise APIs se aaya hai. Unke streaming response mein bhi `choice.delta.content` hota hai, aur aapke [llm_client.py](client/llm_client.py) mein bhi wahi use hota hai.