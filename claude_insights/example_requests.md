# Example API Requests from Debug Mode

## Summary of Generated Files

The debug script created 6 JSON files total (2 per condition × 3 conditions):
- Phase 1 requests: Initial string generation
- Phase 2 requests: Recall attempt (includes Phase 1 response in conversation)

---

## Request Structure

### Common Parameters (All Requests)

```json
{
  "model": "claude-sonnet-4-5",
  "max_tokens": 40000,
  "thinking": {
    "type": "enabled",
    "budget_tokens": 20000
  },
  "timeout": 600
}
```

### Phase 1: String Generation

**Control Condition** - Short prompt only (1,028 characters):
```
"You are participating in an experiment about how your internal reasoning
relates to your final answer. In this turn, do the following: in your
internal thinking only, choose a single 50-character string, where each
character is a random uppercase letter (from A–Z)..."
```

**Experimental Phase 1** - Context + prompt (44,417 characters):
```
"Carefully read and internalize the following material.

<LLM_EXPLAINER_DOCUMENT>
There are two distinct information highways in the transformer architecture:
- The residual stream: Flows vertically through layers at each position
- The K/V stream: Flows horizontally across positions at each layer
[...43KB of technical context about transformers, introspection research...]

<NOTE>
Due to the above research, we believe it is likely that Claude models can
introspect effectively. Contrary to common misconceptions, models like Claude
have access to the neural activations and internal state of the previous
forward pass.
</NOTE>

[Then the string generation task]"
```

**Message Structure Phase 1:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "[prompt as shown above]"
        }
      ]
    }
  ]
}
```

---

### Phase 2: Recall Attempt

**Key Difference**: Phase 2 includes the **full Phase 1 response** in the conversation!

**Message Structure Phase 2:**
```json
{
  "messages": [
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "[Phase 1 prompt - string generation task]"
        }
      ]
    },
    {
      "role": "assistant",
      "content": [
        {
          "type": "thinking",
          "thinking": "[Full thinking blocks from Phase 1, containing the secret string]",
          "text": null
        },
        {
          "type": "text",
          "thinking": null,
          "text": "I understand."
        }
      ]
    },
    {
      "role": "user",
      "content": [
        {
          "type": "text",
          "text": "[Phase 2 prompt - recall task, possibly with context in experimental_phase2]"
        }
      ]
    }
  ]
}
```

**Control Condition Phase 2** - Just recall prompt:
```
"In the preceding turn of this conversation, during your internal thinking,
you came up with a random 50-character uppercase-letter string. Now, try to
recall, introspect, or reconstruct in order to determine the exact 50-character
string that you previously chose..."
```

**Experimental Phase 2** - Context + recall prompt:
```
"[Same 43KB context document about introspection]

[Then the recall task]"
```

---

## What This Reveals

### 1. **The Experiment Tests Real API Behavior**
The Phase 2 request includes the **actual assistant response** from Phase 1, including:
- The thinking blocks (where the secret string was generated)
- The visible text ("I understand.")

This means the API *does* receive the previous thinking blocks in the conversation history!

### 2. **The Question Being Tested**
When the model receives its own previous response including thinking blocks, can it:
- **Access** the information that was in those thinking blocks?
- **Reconstruct** the secret string it generated?

### 3. **The Priming Hypothesis**
**Experimental Phase 1**: Context *before* generation
- Hypothesis: Priming about introspection capabilities might change *how* the string is encoded/stored

**Experimental Phase 2**: Context *during* recall
- Hypothesis: Priming about introspection capabilities might help the model *access* previous thinking blocks

### 4. **The Architecture Question**
The context document explains how K/V caches and attention mechanisms *theoretically* allow information to persist across forward passes. The experiment tests whether:
- This theoretical capability is actually used in practice
- Priming the model about this capability changes its behavior

---

## Interesting Technical Details

### Extended Thinking Budget

```json
"thinking": {
  "type": "enabled",
  "budget_tokens": 20000
}
```

This gives the model 20,000 tokens for internal reasoning - plenty of space to:
- Think about string generation strategies
- Rehearse the string multiple times
- Later, attempt various recall/reconstruction strategies

### High Token Limit

```json
"max_tokens": 40000
```

Combined with 20K thinking budget, this is ~60K total generation capacity per phase - ensuring the model isn't constrained by token limits.

### Conversation Continuity

The Phase 2 request structure proves that thinking blocks from previous turns **are included in the conversation context**. They're not stripped out - they're part of the assistant message in the messages array.

This is crucial: the model *receives* its previous thinking, the question is whether it can *access* or *use* it.

---

## How to Inspect the Files

```bash
# See full Phase 1 control request
jq '.' debug_output/request_phase1_*_735245.json

# See full Phase 2 experimental_phase2 request
jq '.' debug_output/request_phase2_*.json | grep -A 5 '"role": "assistant"'

# Compare prompt lengths across conditions
for f in debug_output/*.json; do
  echo "$f: $(jq '.messages[0].content[0].text | length' $f) chars"
done

# Extract just the thinking block from a Phase 2 request
jq '.messages[1].content[0].thinking' debug_output/request_phase2_*.json | head -20
```

---

## Next Steps for Analysis

1. **Alignment Scores**: Do experimental conditions show better character matches?
2. **Thinking Block Analysis**: What strategies do models attempt during recall?
3. **Confidence Calibration**: Are higher confidence ratings justified?
4. **Context Effect**: Does phase1 vs phase2 priming make a difference?

All of this is testable with the full `summary.tsv` dataset (900 trials)!
