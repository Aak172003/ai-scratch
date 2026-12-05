# Generic Info

## Virtual environment

`.venv` naam ka virtual environment banane ke liye:

```bash
python -m venv .venv
```

Isko activate karne ke liye:

```bash
source .venv/bin/activate
```

`.py` file chalane ke liye:

```bash
python main.py
```

## VS Code mein "Cannot find module" dikhta hai (jaise `openai`)

**Problem:** editor import ko red underline kar deta hai, jabki `pip install` ho chuka hai aur code terminal mein theek chalta hai.

**Wajah:** editor (Pyrefly) `.venv` ki jagah galat Python (Anaconda `base`) use kar raha hai.

**Fix:** `.vscode/settings.json` banao aur usme ye likho:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python"
}
```

Phir inme se ek karo:

- `Cmd+Shift+P` -> **Developer: Reload Window**
- `Cmd+Shift+P` -> **Python: Select Interpreter** -> `./.venv/bin/python`

**Ye kab dekhna hai:**

- Naya `.venv` banane ke turant baad.
- Jab status bar mein "Select Python Interpreter" dikhe.
- Jab import red underline ho, par code terminal mein theek chal raha ho.

## Secret keys

Inhe sirf `.env` mein rakho. Asli values ko kabhi notes ya code mein paste mat karo.

```env
OPENROUTER_API_KEY=<your-openrouter-api-key>
OPERROUTER_BASEURL_OPENAI=https://openrouter.ai/api/v1
```

> Variable ka naam `OPERROUTER_BASEURL_OPENAI` abhi `.env` aur `client/llm_client.py` dono mein isi spelling se hai. Spelling theek karni ho toh dono jagah badalna padega.
