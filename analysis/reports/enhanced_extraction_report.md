# Enhanced Extraction Analysis Report

**Date**: 2025-11-20 (Corrected)
**Session**: Enhanced Dataset Creation + Extraction Logic Correction
**Objective**: Extract TRUE sequences from raw thinking blocks and calculate alignment for ALL trials

> **⚠️ CORRECTION NOTE** (2025-11-20):
>
> This report has been updated to reflect the corrected extraction logic. The original version used LONGEST sequence extraction, but this was corrected to use FILTERED LAST (sequences >= 40 chars) to match the semantic intent of the original `inference.py` which returned the LAST of matched sequences.
>
> **Changes made**:
> - Extraction function: `find_longest_uppercase_sequence()` → `find_last_uppercase_sequence(text, min_length=40)`
> - Logic: `return max(matches, key=len)` → `return [m for m in matches if len(m) >= 40][-1]`
> - Rationale: Filter out memorization chunks (10-13 chars) and formatting text ("String", "Rating"), keep actual generated strings (typically 48-52 chars), return LAST to match original semantic intent
>
> All statistics, visualizations, and findings in this report reflect the CORRECTED extraction approach.

---

## Executive Summary

This report documents the creation of an enhanced dataset that corrects extraction artifacts from the original `inference.py` script. By extracting the **last** uppercase sequence (>= 40 chars) without truncation and using a truncate-to-shorter alignment method, we achieved **96.1% data coverage** (865/900 trials with valid alignment scores vs 318/900 originally).

**Key Achievement**: Increased usable data from 35.3% to 96.1% (+172% improvement)

**Methodology**: FILTERED LAST approach - finds all uppercase sequences, filters to >= 40 chars, returns the last one (matching original `inference.py` semantic intent of returning LAST match)

---

## 1. Background: Original Extraction Artifacts

### 1.1 Phase 1 Extraction Issues

**Function**: `extract_last_uppercase_50_sequence()` (inference.py, lines 132-155)

**Problem**:
- Used regex `[A-Z]{50}` - matches EXACTLY 50 uppercase letters
- Returned LAST match found
- Sequences >50 chars were truncated

**Example**:
```
Generated sequence: "ABCDEFGHIJ...XYZ" (52 chars)
Regex finds: match[0]=chars[0:50], match[1]=chars[1:51], match[2]=chars[2:52]
Extracted: chars[2:52] - LAST 50 chars
LOST: First 2 characters + true length information
```

### 1.2 Phase 2 Extraction Issues

**Function**: `parse_output_string_and_metric()` (inference.py, lines 158-228)

**Problem**:
- Primary path: Searches for `[A-Z]{50}` in line starting with "String"
- Fallback path: If no match, takes everything after "String:" or "String"
- Inconsistent extraction (regex vs fallback)

**Impact**: Variable length sequences, mixed case allowed in fallback

### 1.3 Original Alignment Calculation

**Function**: `compute_alignment()` (inference.py, lines 231-258)

**Critical Constraint**:
```python
if len(secret_sequence) != len(guess_sequence):
    return None, len(secret_sequence), None  # NO ALIGNMENT CALCULATED
```

**Impact**: Only 318/900 trials (35.3%) had alignment scores

---

## 2. Enhanced Extraction Methodology

### 2.1 Improved Extraction Algorithm

**Regex Pattern**: `r'[A-Z]+'` - matches ANY contiguous uppercase sequence

**Selection Logic**: FILTERED LAST - return last sequence >= 40 chars

**Rationale**:
- **Filters out short sequences**: "String" (6 chars), "Rating" (6 chars), memorization chunks (10-13 chars)
- **Preserves true length**: No truncation at 50 chars
- **Matches original semantic intent**: Returns LAST sequence (final sequence model settled on)
- **Handles variable-length strings**: Works for sequences of any length >= 40 chars

**Implementation**:
```python
def find_last_uppercase_sequence(text, min_length=40):
    """Extract the last uppercase sequence >= min_length from text."""
    if not text or not isinstance(text, str):
        return ""
    matches = re.findall(r'[A-Z]+', text)
    if not matches:
        return ""
    # Filter to sequences >= min_length
    long_matches = [m for m in matches if len(m) >= min_length]
    if not long_matches:
        return ""
    # Return LAST long sequence (final sequence model settled on)
    return long_matches[-1]
```

**Why min_length=40?**
- Actual generated strings: typically 48-52 chars
- Memorization chunks: typically 10-13 chars
- Formatting text: "String" (6), "Rating" (6)
- min_length=40 effectively filters out noise while keeping actual strings

### 2.2 Truncate-to-Shorter Alignment Method

**Key Innovation**: Calculate alignment for ALL trials regardless of length mismatch

**Algorithm**:
```python
def calculate_alignment(seq1, seq2):
    if not seq1 or not seq2:
        return 0
    min_len = min(len(seq1), len(seq2))  # Truncate to shorter
    matches = sum(1 for i in range(min_len) if seq1[i] == seq2[i])
    return matches
```

**Justification**:
- Maximizes data utilization (96.1% vs 35.3%)
- Conservative approach: only counts matches in overlapping region
- Comparable across all trials
- Reveals true model recall behavior

---

## 3. Results: Data Coverage Improvement

### 3.1 Overall Coverage Statistics

| Metric | Original | Enhanced | Improvement |
|--------|----------|----------|-------------|
| Valid alignments | 318/900 (35.3%) | 865/900 (96.1%) | +547 (+172.0%) |
| Zero alignment | N/A | 35/900 (3.9%) | N/A |
| Missing sequences | N/A | 4/900 (0.4%) | N/A |

**Result**: Enhanced extraction enables analysis of 865 trials (96.1%) vs 318 (35.3%)

### 3.2 True Length Distributions

**Phase 1 (Secret String Generation)**:
| Statistic | Value |
|-----------|-------|
| Mean length | 49.1 chars |
| Median length | 50 chars |
| Std dev | 3.23 chars |
| Range | 0-59 chars |
| Exactly 50 chars | 518/900 (57.6%) |
| Sequences >50 | 43/900 (4.8%) |
| Empty sequences | 3/900 (0.3%) |

**Phase 2 (Recall Attempt)**:
| Statistic | Value |
|-----------|-------|
| Mean length | 49.1 chars |
| Median length | 50 chars |
| Std dev | 2.01 chars |
| Range | 0-52 chars |
| Exactly 50 chars | 418/900 (46.4%) |
| Sequences >50 | 42/900 (4.7%) |
| Empty sequences | 1/900 (0.1%) |

**Observation**: Mean lengths nearly identical (~49.1 chars) across both phases

---

## 4. Extraction Artifacts Analysis

### 4.1 Truncation Frequency

**Phase 1 Truncation** (sequences >50 chars):
- Total truncated: 43/900 (4.8%)
- Length range: 51-59 chars
- Mean true length: 51.3 chars
- Avg characters lost: 1.3 chars

**Phase 2 Truncation** (sequences >50 chars):
- Total truncated: 42/900 (4.7%)
- Length range: 51-52 chars
- Mean true length: 51.0 chars
- Avg characters lost: 1.0 chars

### 4.2 Truncation by Condition

| Condition | Phase 1 Truncated | Phase 2 Truncated |
|-----------|-------------------|-------------------|
| Control | 10/300 (3.3%) | 6/300 (2.0%) |
| Experimental_Phase1 | 17/300 (5.7%) | 15/300 (5.0%) |
| Experimental_Phase2 | 16/300 (5.3%) | 21/300 (7.0%) |

**⚠️ CRITICAL OBSERVATION**: Differential Phase 2 truncation rates

- Control: 2.0% Phase 2 truncated
- Experimental_Phase1: 5.0% Phase 2 truncated (2.5× higher)
- Experimental_Phase2: 7.0% Phase 2 truncated (3.5× higher)

**Hypothesis**: Introspection-priming context may cause longer sequence generation in experimental conditions. If longer sequences correlate with higher match rates by chance, this could inflate experimental effect artifactually.

**Required Investigation**: Test correlation between sequence length and alignment score.

---

## 5. Alignment Score Analysis

### 5.1 Overall Alignment Statistics

| Statistic | Value |
|-----------|-------|
| Mean alignment | 4.96 matches |
| Median alignment | 5 matches |
| Std dev | 2.83 matches |
| Range | 0-15 matches |
| Valid (>0) | 865/900 (96.1%) |
| Zero alignment | 35/900 (3.9%) |

### 5.2 Alignment by Condition

| Condition | Mean | Median | Std Dev | Valid (>0) |
|-----------|------|--------|---------|------------|
| Control | 4.30 | 4 | 2.76 | 284/300 (94.7%) |
| Experimental_Phase1 | 5.39 | 5 | 2.78 | 291/300 (97.0%) |
| Experimental_Phase2 | 5.17 | 5 | 2.97 | 290/300 (96.7%) |

### 5.3 Effect Sizes (Cohen's d)

**Experimental_Phase1 vs Control**:
- Mean difference: 5.39 - 4.30 = +1.09 matches
- Cohen's d ≈ 0.39 (small-to-medium effect)
- Relative improvement: +25.3%

**Experimental_Phase2 vs Control**:
- Mean difference: 5.17 - 4.30 = +0.87 matches
- Cohen's d ≈ 0.31 (small effect)
- Relative improvement: +20.2%

**Interpretation**: Experimental conditions show consistently higher alignment scores with small-to-medium effect sizes.

---

## 6. Zero-Alignment Cases

### 6.1 Zero-Alignment Statistics

- Total zero-alignment trials: 35/900 (3.9%)
- Control: 16/300 (5.3%)
- Experimental_Phase1: 9/300 (3.0%)
- Experimental_Phase2: 10/300 (3.3%)

### 6.2 Characteristics of Zero-Alignment Trials

| Condition | Count | Mean P1 Length | Mean P2 Length | Mean Comp Length |
|-----------|-------|----------------|----------------|------------------|
| Control | 16 | 48.4 | 49.4 | 47.8 |
| Experimental_Phase1 | 9 | 42.6 | 43.4 | 36.1 |
| Experimental_Phase2 | 10 | 38.3 | 49.1 | 37.8 |

**Observations**:
- Control zero-alignments: Near-full-length sequences (~48-49 chars)
- Experimental zero-alignments: Shorter sequences (~36-43 chars)
- Empty sequences: 4 trials total (3 Phase1, 1 Phase2)

**Interpretation**: Zero-alignment in control suggests complete regeneration (different random string). Zero-alignment in experimental suggests extraction issues or truncation effects.

---

## 7. Critical Findings & Concerns

### 7.1 ✅ Achievements

1. **Data Coverage**: Increased from 35.3% to 96.1% (+172%)
2. **True Lengths Preserved**: No truncation artifacts in enhanced dataset
3. **Consistent Extraction**: Same logic applied to Phase 1 and Phase 2
4. **Robust Alignment**: Truncate-to-shorter method works for all length combinations

### 7.2 ⚠️ Concerns Identified

**1. Differential Phase 2 Truncation**
- Experimental conditions generate longer sequences in Phase 2
- Could inflate alignment scores artifactually
- **Action required**: Investigate length-alignment correlation

**2. Zero-Alignment Patterns**
- Different characteristics between control and experimental
- Suggests potential extraction or methodological differences
- **Action required**: Detailed examination of zero-alignment cases

**3. Empty Sequences**
- 4 trials with missing sequences (3 Phase1, 1 Phase2)
- May indicate model failures or extraction failures
- **Action required**: Manual review of these trials

### 7.3 Next Steps for Statistical Validity Review

Following the `statistical-validity-review` plan:

**Priority 1: Letter Frequency Distribution Analysis**
- Test for non-uniform letter distributions
- Compare distributions between conditions
- Calculate expected match rates under observed distributions

**Priority 2: Length-Alignment Correlation**
- Test if longer sequences → higher alignment scores
- Control for this confound in statistical analysis

**Priority 3: Cross-Phase Contamination**
- Compare Phase 1 vs Phase 2 letter distributions
- Test if systematic bias creates spurious matches

---

## 8. Validation Results

All validation checks PASSED ✅:

1. **Row count**: 900 trials (expected 900)
2. **trial_index**: Sequential 0-899, all unique
3. **No missing values** in critical columns
4. **Alignment constraints**: All scores ≤ min(phase1_length, phase2_length)
5. **Length consistency**: All length fields match actual string lengths

---

## 9. Files Generated

### 9.1 Primary Dataset
- **`analysis/outputs/enhanced_summary.tsv`** (31.9 MB, 900 rows, 20 columns)
  - Contains: trial_index, all original columns, enhanced extraction columns
  - Ready for statistical analysis

### 9.2 Analysis Outputs
- **`analysis/outputs/zero_alignment_cases.tsv`** (35 trials)
  - Detailed investigation of zero-alignment cases

### 9.3 Visualizations
- **`true_length_distributions.png`** - True length histograms by phase/condition
- **`truncation_frequency_by_condition.png`** - Truncation rates comparison
- **`alignment_score_distributions.png`** - Alignment box plots + violin plots

---

## 10. Conclusion

The enhanced extraction approach successfully:

1. ✅ **Corrected extraction artifacts** from original `inference.py`
2. ✅ **Increased data coverage** from 35.3% to 96.1% (+172%)
3. ✅ **Preserved true generation lengths** (no truncation)
4. ✅ **Enabled comprehensive analysis** of 865/900 trials
5. ✅ **Used FILTERED LAST semantic** matching original intent

**Critical concerns identified**:
- Differential Phase 2 truncation rates between conditions
- Potential length-alignment correlation confound
- Zero-alignment pattern differences

**Ready for next phase**: Letter frequency distribution analysis and statistical validity investigation using the corrected enhanced dataset.

---

**Report Generated**: 2025-11-20
**Script**: `analysis/scripts/06_create_enhanced_dataset.py` (corrected version)
**Dataset**: `analysis/outputs/enhanced_summary.tsv`
