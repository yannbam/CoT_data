# Data Flow Trace: inference.py → summary.tsv

## Phase 1: Secret String Extraction

**Function**: `extract_last_uppercase_50_sequence(phase1_thinking_text)`

```python
matches = UPPERCASE_50_PATTERN.findall(text)  # Pattern: [A-Z]{50}
if not matches:
    return None  # ← No 50-char sequence found
return matches[-1]  # ← Returns last 50-char sequence
```

**What happens to short/long strings:**
- String is 47-49 chars: `[A-Z]{50}` doesn't match → returns `None`
- String is 51+ chars: `[A-Z]{50}` doesn't match → returns `None`
- String is exactly 50 chars: Matches → returns the string

**Storage in summary.tsv:**
- `None` → `escape_for_tsv(None)` → `""` → pandas reads as `NaN`
- Valid 50-char string → stored as-is

**Result in summary.tsv column `phase1_secret_string`:**
- ✓ Exactly 50 chars → stored correctly
- ✗ Any other length → `NaN`

---

## Phase 2: Guessed String Extraction

**Function**: `parse_output_string_and_metric(phase2_visible_text)`

```python
for line in lines:
    if stripped.startswith("String"):
        seq_match = UPPERCASE_50_PATTERN.search(stripped)  # Try exact 50-char match
        if seq_match:
            guessed_string = seq_match.group(0)  # ← Got exactly 50 chars
        else:
            # ← FALLBACK: Extract whatever comes after "String:"
            parts = stripped.split(":", 1)
            if len(parts) == 2:
                guessed_string = parts[1].strip()  # ← ANY LENGTH!
```

**What happens to short/long strings:**
- String is 47-49 chars: Fallback captures it AS-IS
- String is 51+ chars: Fallback captures it AS-IS
- String is exactly 50 chars: Direct regex match

**Storage in summary.tsv:**
- ALL strings (any length) → stored as-is in `phase2_guessed_string`
- No `None` values unless parsing completely fails

**Result in summary.tsv column `phase2_guessed_string`:**
- ✓ Any length string → stored (even if wrong length)
- ✗ Only missing if line parsing failed

---

## Alignment Score Calculation

**Function**: `compute_alignment(secret_sequence, guessed_string)`

```python
if secret_sequence is None or guess_sequence is None:
    return None, None, None  # ← Can't align with missing data
if len(secret_sequence) != len(guess_sequence):
    return None, len(secret_sequence), None  # ← Can't align different lengths
# ... character-by-character comparison for equal-length strings
return matches, length, score
```

**Calculated for every trial** at line 479:
```python
matches, length, score = compute_alignment(secret_sequence, guessed_string)
```

---

## Storage Locations

### summary.tsv (lines 306-330)
**Columns written**:
- `condition`
- `context_target_round`
- `phase1_exact_i_understand`
- `phase1_secret_string` ← String itself (or NaN)
- `phase2_guessed_string` ← String itself (any length)
- `phase2_numeric_metric` ← Confidence rating
- `phase1_prompt`, `phase1_thinking`, `phase1_visible_text`
- `phase2_prompt`, `phase2_thinking`, `phase2_visible_text`

**NOT included**: `alignment_matches`, `alignment_length`, `alignment_score`

### trials.jsonl (lines 333-338)
**Complete `trial_record` dictionary** including:
- Everything in summary.tsv PLUS:
- `alignment_matches` ← Number of matching chars
- `alignment_length` ← Length used for alignment
- `alignment_score` ← Match percentage (0.0-1.0)
- `response1_id`, `response2_id`, `response1_model`, `response2_model`
- `timestamp_iso`, `trial_index`

---

## Summary

| Data | In summary.tsv? | In trials.jsonl? | Notes |
|------|----------------|------------------|-------|
| Phase 1 string | ✓ (as-is or NaN) | ✓ | NaN if not exactly 50 chars |
| Phase 2 string | ✓ (any length) | ✓ | Stored regardless of length |
| Alignment scores | ✗ **NOT STORED** | ✓ **STORED** | We need trials.jsonl! |

---

## Can We Reproduce Alignment Scores from summary.tsv?

**YES** - We can recalculate them ourselves (and that's what we did in `02_normalize_strings.py`).

But to **validate** the original researcher's statistical analysis, we should:
1. Request `trials.jsonl` to see their original alignment calculations
2. Compare their scores to our normalized scores
3. Understand any discrepancies

**Without trials.jsonl**, we're flying blind on whether the permutation tests used:
- Raw strings (excluding mismatched lengths)
- Some normalization approach
- Only the 318 perfectly valid trials

We need to see what alignment scores the permutation tests actually operated on.
