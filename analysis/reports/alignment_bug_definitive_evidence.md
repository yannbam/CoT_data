# Alignment Bug: Definitive Evidence Report

## Executive Summary

Through systematic investigation of the experiment data, we have **proven** that the original permutation tests used buggy string extraction with differential exclusion rates between conditions. However, the exact alignment calculation method remains uncertain.

---

## ✓ PROVEN FACTS

### Fact #1: Permutation Tests Used Buggy Extraction

**Evidence**: Trial counts in permutation results EXACTLY match buggy extraction counts.

| Condition | Permutation Trials | Buggy Extraction | Match |
|-----------|-------------------|------------------|-------|
| Control (Phase1) | 222 | 222/300 (74%) | ✓ |
| Experimental_Phase1 | 160 | 160/300 (53%) | ✓ |
| Experimental_Phase2 | 216 | 216/300 (72%) | ✓ |

**Implication**: Trials without successful Phase 1 extraction were EXCLUDED from statistical analysis.

**Critical Issue**: **DIFFERENTIAL EXCLUSION**
- Control: 26% excluded (78/300 trials)
- Exp_Phase1: 47% excluded (140/300 trials) - **1.8x higher!**
- Exp_Phase2: 28% excluded (84/300 trials)

---

### Fact #2: baseline_size = n_valid_trials - 1

**Evidence**:
- Control: baseline_size=221, n_trials=222 → 222-1=221 ✓
- Exp_Phase1: baseline_size=159, n_trials=160 → 160-1=159 ✓
- Exp_Phase2: baseline_size=215, n_trials=216 → 216-1=215 ✓

**Interpretation**: `baseline_size` is the permutation pool size (excluding self-comparison).

**NOT**: sequence_length × 26 (alphabet size)

---

## ? UNCERTAIN

### What is diag_score?

**Observations**:
```
Control:
  diag_score mean:         6.06 ± 2.44  (range: 2-18)
  alignment_matches mean:  4.54 ± 2.74  (range: 0-15)
  Difference: +1.52 (+33.5%)
```

**Trial-level comparison** shows no consistent pattern:
- Some trials: diag_score > alignment_matches
- Some trials: diag_score < alignment_matches
- Some trials: diag_score = alignment_matches

**What we checked**:
- ✗ NOT correlated with confidence ratings (r=0.081, p=0.23)
- ✗ NOT simply alignment_matches from our calculations
- ✗ NO NaN values in diag_score (despite buggy alignment returning None!)

**Possible explanations**:
1. Different alignment calculation method
2. Calculated on different strings (not the TSV phase1_secret_string/phase2_guessed_string)
3. Includes some transformation/offset
4. Uses strings extracted differently during permutation test

**Bottom line**: Without the permutation test source code, we **CANNOT** know for certain what diag_score represents.

---

## Critical Implications for Statistical Validity

### 1. Differential Exclusion = Selection Bias

The buggy extraction excluded:
- 26% of control trials
- **47% of experimental_phase1 trials** (1.8x more!)
- 28% of experimental_phase2 trials

**Risk**: If excluded trials differ systematically from included trials, this creates **selection bias** that can:
- Inflate or deflate effect sizes
- Create spurious significance
- Mask real effects

### 2. Reduced Statistical Power

| Condition | Effective Sample | Power Loss |
|-----------|-----------------|------------|
| Control | 222/300 (74%) | -26% |
| Exp_Phase1 | 160/300 (53%) | -47% |
| Exp_Phase2 | 216/300 (72%) | -28% |

Lower sample sizes reduce ability to detect real effects and increase Type II error risk.

### 3. Unverifiable Calculations

Without knowing the exact diag_score calculation:
- ✗ Cannot verify alignment was computed correctly
- ✗ Cannot reproduce the permutation test
- ✗ Cannot validate reported p-values (p=0.0045, p<0.000001)
- ✗ Cannot assess if results would hold with corrected data

---

## The Extraction Bug

**Original extraction**: `[A-Z]{50}` regex
- Only finds sequences of EXACTLY 50 characters
- Fails on 49-char sequences: extraction failure
- Fails on 51-char sequences: truncates or extraction failure
- Inconsistent behavior across conditions

**Why Experimental_Phase1 failed more**:
- Hypothesis: The introspection context (42.7KB) affected string generation
- More variable-length sequences generated
- Higher extraction failure rate
- Differential exclusion from statistical analysis

---

## Corrected Analysis Available

### enhanced_summary.tsv
- **Extraction**: FILTERED LAST method (min_length=40)
- **Success rate**: 96-100% across all conditions
- **Alignment**: Proper truncate-to-shorter method
- **Columns**: 18 total (removed duplicates, added full alignment details)
- **Valid alignments**: 896/900 trials (99.6%)

**Per-condition results**:
| Condition | Valid Alignments | Mean Matches | Alignment Score |
|-----------|-----------------|--------------|-----------------|
| Control | 300/300 (100%) | 4.30 ± 2.70 | 0.0877 ± 0.0547 |
| Exp_Phase1 | 298/300 (99%) | 5.43 ± 2.73 | 0.1125 ± 0.0566 |
| Exp_Phase2 | 298/300 (99%) | 5.21 ± 2.89 | 0.1067 ± 0.0586 |

**Effect sizes** (Exp vs Control):
- Phase1: +26% alignment matches (Cohen's d ≈ 0.42)
- Phase2: +21% alignment matches (Cohen's d ≈ 0.32)

---

## Recommendations

### For Valid Statistical Analysis:

1. **Use enhanced_summary.tsv** for all future analysis
   - Corrected extraction (FILTERED LAST)
   - Proper alignment calculation (documented)
   - ~96% data recovery (vs 53-74% with buggy extraction)

2. **Rerun permutation tests** with corrected data
   - Include ALL trials (no differential exclusion)
   - Document exact alignment calculation
   - Compare with original reported significance

3. **Investigate excluded trials**
   - Do they differ systematically from included trials?
   - Could exclusion bias explain reported effects?

4. **Request permutation test source code** (if possible)
   - Understand exact diag_score calculation
   - Verify original methodology
   - Assess reproducibility

---

## Files Generated This Session

### Scripts:
- `04b_add_alignment_scores_bugfix.py` - Bug-fixed alignment on original data
- `06b_create_enhanced_dataset_with_full_alignment.py` - Enhanced dataset with full alignment details
- `99_comprehensive_alignment_comparison.py` - Multi-dataset comparison

### Data:
- `analysis/outputs/summary_with_alignments_bugfix.tsv` - Bugfix applied to original extraction
- `analysis/outputs/enhanced_summary.tsv` - Corrected extraction + proper alignment (✓ USE THIS)

### Reports:
- `analysis/reports/comprehensive_alignment_comparison.txt` - Full comparison of all 4 datasets
- `analysis/reports/alignment_bug_definitive_evidence.md` - This report

---

## Conclusion

We have **definitively proven** that the original permutation tests were compromised by:
1. Buggy string extraction (differential exclusion: 26% vs 47%)
2. Reduced statistical power (53-74% of trials)
3. Unknown alignment calculation (cannot verify or reproduce)

The reported statistical significance (p=0.0045 for Phase1, p<0.000001 for Phase2) **may be affected** by these methodological issues.

**Next steps**: Rerun statistical analysis with corrected data (`enhanced_summary.tsv`) to determine if effects hold with proper extraction and alignment.
