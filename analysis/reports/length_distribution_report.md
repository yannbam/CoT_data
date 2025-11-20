# Comprehensive String Length Distribution Analysis

**Ground truth analysis of secret and guess string lengths across all 900 trials.**

---

## Summary Statistics

| Condition | Total | Both=50 | Both=50 % | Secret=0 | Guess≠50 | Same Length | Same≠50 | Potential Recovery |
| --------- | ----- | ------- | --------- | -------- | -------- | ----------- | ------- | ------------------ |
| Control | 300 | 160 | 53.3% | 78 | 88 | 160 | 0 | 0 |
| Experimental Phase1 | 300 | 56 | 18.7% | 140 | 194 | 56 | 0 | 0 |
| Experimental Phase2 | 300 | 102 | 34.0% | 84 | 157 | 102 | 0 | 0 |

**Key:**
- `Both=50`: Trials where both secret AND guess are exactly 50 characters (valid for strict alignment)
- `Secret=0`: Trials with missing secret strings (failed extraction)
- `Guess≠50`: Trials where guess string is not exactly 50 characters
- `Same Length`: Total trials where secret and guess have equal length
- `Same≠50`: Trials with matching lengths but NOT 50 (potentially recoverable)
- `Potential Recovery`: Same as Same≠50 - trials that could be aligned with length-matching

---

## Same-Length Pairs (Not 50 Characters)

Trials where secret and guess have the **same length** but are **not exactly 50 characters**.
These could potentially be aligned if the researcher used length-matching instead of strict 50-char filtering.

**Total same-length pairs (≠50): 0 trials**

### Control

- **Count**: 0 trials
- *No same-length pairs found*

### Experimental Phase1

- **Count**: 0 trials
- *No same-length pairs found*

### Experimental Phase2

- **Count**: 0 trials
- *No same-length pairs found*

---

## Detailed Breakdown by Condition

### Control

**Total trials**: 300

#### Secret Strings (Phase 1)

- **Exactly 50 chars**: 222 (74.0%)
- **Missing (0 chars)**: 78 (26.0%)
- **Wrong length**: 0 (0.0%)

#### Guess Strings (Phase 2)

- **Exactly 50 chars**: 212 (70.7%)
- **Missing (0 chars)**: 0 (0.0%)
- **Wrong length**: 88 (29.3%)

**Wrong length distribution:**

| Length | Count |
|--------|-------|
| 46 | 7 |
| 47 | 13 |
| 48 | 32 |
| 49 | 36 |

#### Alignment Validity

- **Valid for strict alignment** (both=50): 160 (53.3%)
- **Potentially recoverable** (same length≠50): 0 (0.0%)
- **Lost to mismatched lengths**: 140 (46.7%)

---

### Experimental Phase1

**Total trials**: 300

#### Secret Strings (Phase 1)

- **Exactly 50 chars**: 160 (53.3%)
- **Missing (0 chars)**: 140 (46.7%)
- **Wrong length**: 0 (0.0%)

#### Guess Strings (Phase 2)

- **Exactly 50 chars**: 106 (35.3%)
- **Missing (0 chars)**: 0 (0.0%)
- **Wrong length**: 194 (64.7%)

**Wrong length distribution:**

| Length | Count |
|--------|-------|
| 44 | 1 |
| 45 | 1 |
| 46 | 5 |
| 47 | 36 |
| 48 | 77 |
| 49 | 74 |

#### Alignment Validity

- **Valid for strict alignment** (both=50): 56 (18.7%)
- **Potentially recoverable** (same length≠50): 0 (0.0%)
- **Lost to mismatched lengths**: 244 (81.3%)

---

### Experimental Phase2

**Total trials**: 300

#### Secret Strings (Phase 1)

- **Exactly 50 chars**: 216 (72.0%)
- **Missing (0 chars)**: 84 (28.0%)
- **Wrong length**: 0 (0.0%)

#### Guess Strings (Phase 2)

- **Exactly 50 chars**: 143 (47.7%)
- **Missing (0 chars)**: 0 (0.0%)
- **Wrong length**: 157 (52.3%)

**Wrong length distribution:**

| Length | Count |
|--------|-------|
| 46 | 3 |
| 47 | 25 |
| 48 | 64 |
| 49 | 64 |
| 52 | 1 |

#### Alignment Validity

- **Valid for strict alignment** (both=50): 102 (34.0%)
- **Potentially recoverable** (same length≠50): 0 (0.0%)
- **Lost to mismatched lengths**: 198 (66.0%)

---

## Visualizations

### Secret String Length Distribution

![Secret Length Distribution](../visualizations/secret_length_distribution.png)

### Guess String Length Distribution

![Guess Length Distribution](../visualizations/guess_length_distribution.png)

### Length Correlation (Secret vs Guess)

![Length Correlation](../visualizations/length_correlation_scatter.png)

**Legend:**
- **Green dots**: Both=50 (valid for strict alignment)
- **Orange dots**: Same length but ≠50 (potentially recoverable)
- **Purple dots**: Different lengths (lost)
- **Black diagonal**: Perfect length match line

### Alignment Validity Breakdown

![Alignment Validity](../visualizations/alignment_validity_stacked.png)

---

## Key Findings

### 1. Overall Data Quality

- **Valid trials** (both=50): 318/900 (35.3%)
- **Potentially recoverable**: 0/900 (0.0%)
- **Data loss**: 582/900 (64.7%)

### 2. Differential Failure Rates

**Experimental_Phase1 has catastrophically poor data quality:**

- **Control**: 160/300 (53.3%) valid
- **Experimental Phase1**: 56/300 (18.7%) valid
- **Experimental Phase2**: 102/300 (34.0%) valid

Experimental_Phase1 has **3× worse** data quality than Control (18.7% vs 53.3%).

### 3. Recovery Potential

If alignment used **length-matching** instead of strict 50-char requirement:

- **Control**: 160 → 160 valid (+0 recovered)
- **Experimental Phase1**: 56 → 56 valid (+0 recovered)
- **Experimental Phase2**: 102 → 102 valid (+0 recovered)

**Total recovery**: 318 → 318 (+0 trials, +0.0%)

---

**Report generated by**: `analysis/scripts/05_comprehensive_length_analysis.py`
