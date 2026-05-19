# Model Setup Report

Generated: 2026-05-19

## Ollama

Command passed:

```powershell
ollama --version
```

Result:

- `ollama version is 0.23.3`

## Initial Model List

Command passed:

```powershell
ollama list
```

Initial result:

- `llama3:latest`
- `qwen3:latest` was missing

## Setup Performed

Command passed:

```powershell
ollama pull qwen3:latest
```

Result:

- Pull completed successfully.
- Pulled model size reported by Ollama: `5.2 GB`.

## Final Model List

Command passed:

```powershell
ollama list
```

Final result:

- `qwen3:latest` - present, ID `500a1f067a9f`, size `5.2 GB`
- `llama3:latest` - present, ID `365c0bd3c000`, size `4.7 GB`

## Safety Confirmation

- No large models other than the explicitly requested `qwen3:latest` were installed.
- Hermes dry-run confirmed the model is available without calling the model.
