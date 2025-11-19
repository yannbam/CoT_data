# Next Session: Apply Researcher's Exact Alignment Logic

## Context

The researcher's `trials.jsonl` is too large to share. Instead, we'll reproduce their alignment calculations exactly.

## Task

**Reproduce the exact alignment scores the researcher computed**, using:
1. Raw data from `summary.tsv`
2. The exact `compute_alignment()` logic from `inference.py` (lines 231-258)

## Implementation Plan

### Script: `04_reproduce_original_alignments.py`

```python
def compute_alignment_original(secret_sequence, guess_sequence):
    """
    EXACT reproduction of inference.py lines 231-258.

    This is what the researcher's trials.jsonl contains.
    """
    if secret_sequence is None or guess_sequence is None:
        return None, None, None

    if len(secret_sequence) != len(guess_sequence):
        # ← KEY: Returns partial result for mismatched lengths
        return None, len(secret_sequence), None

    matches = 0
    for a, b in zip(secret_sequence, guess_sequence):
        if a == b:
            matches += 1

    length = len(secret_sequence)
    score = matches / float(length)

    return matches, length, score
```

### What This Will Show

1. **How many trials have valid alignment scores** using the researcher's exact logic
   - Should match the row counts in `per_run_leak_scores_*.tsv` (382 for Phase1, 438 for Phase2)

2. **Comparison with our normalized approach**:
   - Original: 382 valid (Phase1), 438 valid (Phase2)
   - Normalized: 598 valid
   - Difference: 216 trials recovered by normalization

3. **Validation of permutation test basis**:
   - Confirms what data the permutation tests operated on
   - Allows us to verify the statistical analysis validity

### Expected Output

```
Original Researcher's Alignment Logic:
- Control: 222 valid alignments
- Experimental_phase1: 160 valid alignments
- Experimental_phase2: 216 valid alignments
Total: 598 valid (matches per_run_leak_scores counts!)

Our Normalized Approach:
- Control: 222 valid alignments (same)
- Experimental_phase1: 160 valid alignments (same)
- Experimental_phase2: 216 valid alignments (same)
Total: 598 valid

Conclusion: Researcher already handled the length mismatches somehow!
OR: The counts match because [reason to be discovered]
```

## After This Step

Continue with the main validity analysis:
1. Letter frequency distribution analysis (make-or-break test #1)
2. Alignment score statistical comparison
3. Cross-phase contamination check

## Files Created So Far

- ✅ `analysis/scripts/01_data_loading.py` - Load and validate TSV
- ✅ `analysis/scripts/01a_data_diagnostics.py` - Detailed failure analysis
- ✅ `analysis/scripts/01b_investigate_failures.py` - Example failures
- ✅ `analysis/scripts/02_normalize_strings.py` - Our normalization approach
- ✅ `analysis/scripts/03_investigate_permutation_nans.py` - Permutation NaN analysis
- ✅ `DATA_QUALITY_REPORT.md` - Concise peer-review report
- ✅ `analysis/DATA_FLOW_TRACE.md` - Exact data flow documentation
- 🔲 `analysis/scripts/04_reproduce_original_alignments.py` - **NEXT**
