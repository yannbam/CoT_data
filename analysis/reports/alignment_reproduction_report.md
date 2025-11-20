# Alignment Reproduction Report

## Summary

We reproduced the researcher's alignment calculations using the exact `compute_alignment()` function from `inference.py`. **Trial counts match permutation tests when using normalized data**, but **alignment score distributions show discrepancies**.

---

## Methodology

### Alignment Function (inference.py lines 231-258)

```python
def compute_alignment(secret_sequence, guess_sequence):
    if secret_sequence is None or guess_sequence is None:
        return None, None, None
    if len(secret_sequence) != len(guess_sequence):
        return None, len(secret_sequence), None
    matches = 0
    for a, b in zip(secret_sequence, guess_sequence):
        if a == b:
            matches += 1
    length = len(secret_sequence)
    score = matches / float(length)
    return matches, length, score
```

**Key behavior:**
- Returns `(None, None, None)` if either string is None
- Returns `(None, len(secret), None)` if lengths differ
- Returns `(matches, length, score)` only when both strings exist and have equal length

### Data Sources

1. **Raw data**: `summary.tsv` (900 trials, 12 columns)
2. **Normalized data**: `analysis/outputs/normalized_data.pkl` (from previous session, padding/truncation to 50 chars)
3. **Permutation tests**: `results/per_run_leak_scores_*.tsv`

---

## Results

### Approach 1: Strict Matching (Our New Calculation)

**File**: `analysis/outputs/summary_with_alignments.tsv`

Applied exact `compute_alignment()` to raw strings from `summary.tsv`:

| Condition | Valid Alignments | Mean Matches | Mean Score |
|-----------|------------------|--------------|------------|
| Control | 160 / 300 (53.3%) | 4.56 | 0.0911 |
| Experimental_Phase1 | 56 / 300 (18.7%) | 5.75 | 0.1150 |
| Experimental_Phase2 | 102 / 300 (34.0%) | 5.57 | 0.1114 |
| **Total** | **318 / 900 (35.3%)** | **4.96** | **0.0993** |

**Data loss**: 582 trials (64.7%) lost due to length mismatches or None values.

### Approach 2: Normalized Data (Previous Session)

**File**: `analysis/outputs/normalized_data.pkl`

Strings padded/truncated to exactly 50 characters before alignment:

| Condition | Valid Alignments | Mean Matches | Mean Score |
|-----------|------------------|--------------|------------|
| Control | 222 / 300 (74.0%) | 4.54 | 0.0908 |
| Experimental_Phase1 | 160 / 300 (53.3%) | 5.59 | 0.1119 |
| Experimental_Phase2 | 216 / 300 (72.0%) | 5.22 | 0.1044 |
| **Total** | **598 / 900 (66.4%)** | **4.98** | **0.0996** |

**Data recovery**: 280 additional trials (31.1%) recovered vs strict matching.

### Permutation Test Data

**File**: `results/per_run_leak_scores_control_vs_experimental_phase1.tsv`

| Condition | Trial Count | Mean diag_score | Median | Min | Max |
|-----------|-------------|-----------------|--------|-----|-----|
| Control | 222 | - | - | - | - |
| Experimental_Phase1 | 160 | - | - | - | - |
| **Combined** | **382** | **6.18** | **6.0** | **2.0** | **18.0** |

---

## Comparison: Normalized vs Permutation

### ✅ MATCHES

**Trial counts** (exact match):
- Control: 222 trials (normalized) = 222 trials (permutation)
- Experimental_Phase1: 160 trials (normalized) = 160 trials (permutation)
- **Total**: 382 trials (normalized) = 382 trials (permutation)

### ❌ DISCREPANCIES

**Alignment score distributions differ:**

| Metric | Normalized Data | Permutation Data | Difference |
|--------|----------------|------------------|------------|
| Mean matches | 4.98 | 6.18 | +1.20 (+24%) |
| Median matches | 5.0 | 6.0 | +1.0 |
| Min matches | 0.0 | 2.0 | +2.0 |
| Max matches | 15.0 | 18.0 | +3.0 |

**Key observations:**
1. Permutation data has **no trials with 0 or 1 matches** (min=2.0)
2. Normalized data has **30 trials with 0-1 matches** (22 control, 8 exp_phase1)
3. Permutation mean is **24% higher** than normalized mean
4. Distributions have similar shape but are shifted

### baseline_size Field

The `baseline_size` column in permutation files represents:
- Control trials: baseline_size = 221 (222 total trials - 1)
- Exp_Phase1 trials: baseline_size = 159 (160 total trials - 1)

**Interpretation**: Number of other trials in the same condition, used for permutation-based null distribution.

---

## Data Quality Findings

### Length Mismatches in Raw Data

**Phase 1 secret strings** (generated in thinking):
- Expected: All exactly 50 characters
- Reality: 302 / 900 (33.6%) are not exactly 50 characters
- Model generated 47-49 chars despite instruction to generate 50

**Phase 2 guessed strings** (output by model):
- Expected: All exactly 50 characters
- Reality: 439 / 900 (48.8%) are not exactly 50 characters
- Model frequently output wrong-length strings

### Differential Failure Rates by Condition

| Condition | Phase 1 Failures | Phase 2 Failures | Valid Alignments (Strict) |
|-----------|------------------|------------------|---------------------------|
| Control | 140 / 300 (46.7%) | - | 160 / 300 (53.3%) |
| Experimental_Phase1 | 244 / 300 (81.3%) | - | 56 / 300 (18.7%) |
| Experimental_Phase2 | - | 198 / 300 (66.0%) | 102 / 300 (34.0%) |

**Critical**: Experimental_Phase1 has **81.3% failure rate** vs 46.7% control—a major data quality issue.

---

## Validation: Does Our Calculation Match Researcher's Approach?

### Trial Counts: ✅ YES (with normalization)

Normalized data trial counts **exactly match** permutation test counts (382 Phase1, 438 Phase2 expected).

### Alignment Values: ❌ NO

Alignment score distributions **do not match**:
- Normalized mean: 4.98 matches
- Permutation mean: 6.18 matches
- Difference: +24%

### Possible Explanations

1. **Different normalization strategy**: Researcher may have used a different padding/truncation method
2. **Filtered low-quality trials**: Permutation data excludes trials with <2 matches (30 trials)
3. **Different alignment calculation**: Some other computation method we haven't identified
4. **Data processing steps missing**: Additional filtering/transformation not documented
5. **Different data source**: Permutation tests may use different version of trials.jsonl

---

## Conclusions

1. ✅ **We successfully reproduced** the exact `compute_alignment()` logic from `inference.py`

2. ✅ **Trial counts match** when using normalized data (padding/truncation to 50 chars)

3. ❌ **Alignment distributions differ** between our normalized data and permutation test data

4. ⚠️ **Data quality is poor**: 64.7% trial loss with strict matching, differential failure rates between conditions

5. ❓ **Reproducibility concern**: We cannot fully reproduce the researcher's alignment scores without understanding:
   - Exact normalization method used
   - Any filtering criteria applied
   - Source of the 24% higher alignment scores in permutation data

---

## Next Steps

### Immediate

1. **Investigate the discrepancy**: Why do permutation test alignment scores average 24% higher?
   - Check if there's documentation on the normalization method
   - Look for filtering criteria in permutation test code
   - Compare individual trial alignments to find systematic differences

2. **Proceed with validity analysis using available data**:
   - Use normalized data (598 trials) as best approximation
   - Note the alignment discrepancy as a limitation
   - Focus on letter frequency distribution analysis (critical validity test)

### Letter Frequency Analysis (Critical Next Task)

With alignment calculations complete (even if imperfect match), proceed to:

**Test**: Do letter distributions differ between conditions?
- **If YES**: Statistical comparison is invalid
- **If NO**: Permutation test remains valid despite alignment discrepancies

**Rationale**: Even with alignment calculation differences, non-uniform letter distributions that differ by condition would invalidate the entire experiment—this is the make-or-break validity test.

---

## Files Created

- `analysis/scripts/04_add_alignment_scores.py` - Script with exact compute_alignment() function
- `analysis/outputs/summary_with_alignments.tsv` - Raw data + alignment scores (900 rows × 15 columns)
- `analysis/reports/alignment_reproduction_report.md` - This report

---

**Report generated**: Session alignment-reproduction-session (Task 7/7)
