# Handoff: Complete Debug Output Generation

**Task**: Modify `inference_debug.py` to generate clearly-labeled Phase 2 request files.

---

## Current State

```bash
debug_output/
├── request_phase1_20251118_083536_735107.json  (46KB - experimental)
└── request_phase1_20251118_083536_735245.json  (1.3KB - control)
```

**Problems**:
1. Filenames don't indicate which condition (control vs experimental_phase1 vs experimental_phase2)
2. Only Phase 1 requests were generated - missing Phase 2 requests
3. Phase 2 requests are critical - they show the 3-message structure with thinking blocks

---

## What You Need to Do

### 1. Read These Files (in order)

1. `inference_debug.py` (lines 19-23, 279-337, 533-534, 613-614)
   - Understand MOCK_MODE flag
   - Find `debug_print_api_request()` function
   - See where it's called (twice: Phase 1 and Phase 2)

2. `claude_insights/example_requests.md`
   - Section "Phase 2: Recall Attempt"
   - Shows the 3-message structure you need to capture

### 2. Modify `inference_debug.py`

#### Change 1: Add condition to filename

In `debug_print_api_request()` function signature and body:

```python
# OLD (line ~286):
def debug_print_api_request(phase, model, max_tokens, thinking_config, messages, timeout):
    # ...
    filename = os.path.join(DEBUG_OUTPUT_DIR, f"request_{phase}_{timestamp}.json")

# NEW:
def debug_print_api_request(phase, condition, model, max_tokens, thinking_config, messages, timeout):
    # ...
    filename = os.path.join(DEBUG_OUTPUT_DIR, f"request_{phase}_{condition}.json")
```

#### Change 2: Pass condition when calling

Update both call sites:

```python
# Line ~534 (Phase 1 call):
debug_print_api_request("phase1", condition, MODEL_NAME, MAX_TOKENS, thinking_config, conversation, 600)

# Line ~614 (Phase 2 call):
debug_print_api_request("phase2", condition, MODEL_NAME, MAX_TOKENS, thinking_config, conversation, 600)
```

### 3. Run It

```bash
cd /home/jan/src/CoT_data
python inference_debug.py
```

This should generate 6 files:
```
debug_output/
├── request_phase1_control.json
├── request_phase1_experimental_phase1.json
├── request_phase1_experimental_phase2.json
├── request_phase2_control.json
├── request_phase2_experimental_phase1.json
└── request_phase2_experimental_phase2.json
```

### 4. Verify Phase 2 Structure

Check that Phase 2 files have 3 messages:

```bash
jq '.messages | length' debug_output/request_phase2_*.json
# Should output: 3, 3, 3

# Verify message 2 is assistant with thinking blocks:
jq '.messages[1].role' debug_output/request_phase2_control.json
# Should output: "assistant"

jq '.messages[1].content[0].type' debug_output/request_phase2_control.json
# Should output: "thinking"
```

---

## Why This Matters

**Phase 2 requests show the critical test**: The model receives its own previous thinking blocks (in message #2) and is asked to recall the secret string. This is the actual introspection test happening at the API level.

Without these files, we can't see:
- How thinking blocks are passed in the conversation
- What content is in the assistant message
- The full 3-message structure of the recall phase

---

## Expected Result

After running the modified script, `debug_output/` should contain 6 clearly-labeled JSON files showing the exact API requests for all three conditions in both phases.

**Done when**: You can run `ls debug_output/` and see all 6 files with clear names.
