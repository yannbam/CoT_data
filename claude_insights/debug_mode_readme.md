# Debug Mode for Inference Script

## Overview

`inference_debug.py` is a working copy of the original `inference.py` with added debug capabilities that let you see the exact API requests being sent **without making real API calls**.

## Key Features

### 1. **Mock Mode** (ENABLED by default)
- Set `MOCK_MODE = True` to avoid API costs
- Generates realistic mock responses for both phases
- Shows you exactly what would be sent to the API

### 2. **Detailed API Request Logging**
Every API call prints:
- Model name and configuration
- Max tokens and thinking budget
- Complete message structure
- Content previews for each message block
- Full request saved to JSON file

### 3. **Request Files**
All requests are saved to `debug_output/` as timestamped JSON files:
- `request_phase1_TIMESTAMP.json` - Phase 1 (string generation)
- `request_phase2_TIMESTAMP.json` - Phase 2 (recall attempt)

## How to Use

### See API Requests WITHOUT Making Calls

```python
# inference_debug.py (lines 19-23)
MOCK_MODE = True  # ← Already enabled!
```

Then run:
```bash
python inference_debug.py
```

### Make Real API Calls (with debug output)

```python
# inference_debug.py
MOCK_MODE = False  # ← Change this
```

Then run:
```bash
python inference_debug.py
```

## What Gets Preserved

**All original logic is untouched:**
- ✅ Prompt building (control vs experimental conditions)
- ✅ Conversation structure
- ✅ Response processing
- ✅ String extraction and alignment
- ✅ TSV/JSONL output

**Only additions:**
- Debug logging functions (`debug_print_api_request`, `create_mock_response`, etc.)
- Conditional branching for mock mode
- Request file saving

## Output Structure

### Console Output

```
================================================================================
[DEBUG] === API REQUEST FOR PHASE1 ===
================================================================================

[DEBUG] Model: claude-sonnet-4-5
[DEBUG] Max Tokens: 40000
[DEBUG] Thinking Config: {
  "type": "enabled",
  "budget_tokens": 20000
}
[DEBUG] Timeout: 600s
[DEBUG] Number of messages: 1

[DEBUG] --- Message 1 (role: user) ---
[DEBUG]   Content Block 1: type=text
[DEBUG]   Text length: 1017 characters
[DEBUG]   Text preview: You are participating in an experiment about how your internal reasoning relates to your final answer. In this turn, do the following: in your internal thinking only, choose...

[DEBUG] Full request saved to: debug_output/request_phase1_20251118_153042_123456.json
================================================================================
```

### JSON Files

Complete request payload with:
- `model`: "claude-sonnet-4-5"
- `max_tokens`: 40000
- `thinking`: {"type": "enabled", "budget_tokens": 20000}
- `messages`: [...full message array...]
- `timeout`: 600

## Differences from Original

| Feature | Original | Debug Version |
|---------|----------|---------------|
| API calls | Always made | Optional (mock mode) |
| Request visibility | Hidden | Full console + JSON files |
| Trial count (mock) | 300 per condition | 1 per condition (for speed) |
| Output location | `sonnet_cot_experiment/` | Same + `debug_output/` |

## Example: Understanding the Phases

### Phase 1 Request
**Control condition**: Just the string generation prompt
**Experimental phase1**: Context document + string generation prompt

### Phase 2 Request
**Control condition**: Just the recall prompt (+ Phase 1 response in conversation)
**Experimental phase2**: Context document + recall prompt (+ Phase 1 response)

The Phase 2 request includes **the full conversation history** including the Phase 1 assistant response with thinking blocks.

## Quick Start

```bash
# 1. See what API requests look like (no cost)
python inference_debug.py

# 2. Check the saved JSON files
ls -lh debug_output/
cat debug_output/request_phase1_*.json | jq . | head -50

# 3. Examine the conversation structure in Phase 2
cat debug_output/request_phase2_*.json | jq '.messages[1]' | head -30
```

## Why This Matters

Understanding the exact request structure helps you:
1. **Verify** the experimental conditions are correctly implemented
2. **See** how the context document is injected
3. **Understand** what's in the conversation history for Phase 2
4. **Debug** any unexpected behavior
5. **Reproduce** the experiments with different models/parameters

---

**Note**: The mock responses are simplified but structurally accurate. They show the basic pattern of thinking blocks + text blocks that the real API returns.
