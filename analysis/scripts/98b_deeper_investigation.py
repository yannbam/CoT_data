#!/usr/bin/env python3
"""
Deeper investigation based on initial findings:

EVIDENCE SO FAR:
- diag_score (6.24) is HIGHER than alignment_matches (4.54) by ~1.70
- Trial counts don't match: Permutation has FEWER valid trials
- baseline_size is consistently number_of_trials - 1

HYPOTHESES TO TEST:
1. Maybe researchers filtered out trials with 0 matches?
2. Maybe diag_score is based on DIFFERENT extraction (phase1_secret_string)?
3. Maybe baseline_size represents derangements (permutations excluding identity)?
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def test_zero_match_hypothesis():
    """Test if NaN entries are trials with 0 matches."""
    print("="*80)
    print("HYPOTHESIS 1: NaN entries = trials with 0 alignment matches?")
    print("="*80)

    bugfix = pd.read_csv(PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv", sep='\t')
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )

    # Count trials with 0 matches in bugfix
    control_bugfix = bugfix[bugfix['condition'] == 'control']
    zero_matches = (control_bugfix['alignment_matches'] == 0).sum()
    valid_matches = control_bugfix['alignment_matches'].notna().sum()
    nonzero_matches = ((control_bugfix['alignment_matches'] > 0) & control_bugfix['alignment_matches'].notna()).sum()

    print(f"\nControl condition in bug-fixed data:")
    print(f"  Valid alignments: {valid_matches}")
    print(f"  Trials with 0 matches: {zero_matches}")
    print(f"  Trials with >0 matches: {nonzero_matches}")

    # Count valid entries in permutation
    control_perm = phase1_perm[phase1_perm['condition'] == 'control']
    perm_valid = control_perm['empirical_p'].notna().sum()

    print(f"\nControl condition in permutation data:")
    print(f"  Valid entries: {perm_valid}")

    print(f"\nTest: Does valid_perm ({perm_valid}) match nonzero_bugfix ({nonzero_matches})?")
    if perm_valid == nonzero_matches:
        print("  ✓ YES! Permutation filtered out 0-match trials")
    else:
        print(f"  ✗ NO. Difference: {abs(perm_valid - nonzero_matches)}")


def test_original_extraction_hypothesis():
    """Test if diag_score is based on original phase1_secret_string extraction."""
    print("\n" + "="*80)
    print("HYPOTHESIS 2: diag_score based on ORIGINAL extraction")
    print("="*80)

    print("\nTesting: alignment between phase1_secret_string and phase2_guessed_string")
    print("(Both using researcher's [A-Z]{50} regex)")

    original = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )

    # Calculate alignment using ORIGINAL strings
    def calc_alignment(row):
        s1 = row['phase1_secret_string']
        s2 = row['phase2_guessed_string']

        if pd.isna(s1) or pd.isna(s2):
            return None

        # Truncate to shorter
        min_len = min(len(s1), len(s2))
        if min_len == 0:
            return None

        matches = sum(1 for i in range(min_len) if s1[i] == s2[i])
        return matches

    original['original_alignment'] = original.apply(calc_alignment, axis=1)

    # Compare with permutation diag_score
    control_original = original[original['condition'] == 'control']
    control_perm = phase1_perm[phase1_perm['condition'] == 'control']

    # Get matching trial indices
    control_original = control_original.reset_index(drop=True)
    control_perm = control_perm.reset_index(drop=True)

    # Statistics
    orig_valid = control_original['original_alignment'].notna()
    perm_valid = control_perm['empirical_p'].notna()

    print(f"\nControl - Original extraction alignment:")
    print(f"  Valid: {orig_valid.sum()}")
    print(f"  Mean: {control_original[orig_valid]['original_alignment'].mean():.2f}")
    print(f"  Std: {control_original[orig_valid]['original_alignment'].std():.2f}")

    print(f"\nControl - Permutation diag_score:")
    print(f"  Valid: {perm_valid.sum()}")
    print(f"  Mean: {control_perm[perm_valid]['diag_score'].mean():.2f}")
    print(f"  Std: {control_perm[perm_valid]['diag_score'].std():.2f}")

    # Try to match by run_index
    print("\n" + "-"*80)
    print("Attempting to match trials by run_index...")
    print("-"*80)

    # The permutation file has run_index which should correspond to trial number
    merged = control_perm.merge(
        control_original.reset_index(),
        left_on='run_index',
        right_on='index',
        how='inner'
    )

    matched_valid = (merged['empirical_p'].notna()) & (merged['original_alignment'].notna())
    matched_df = merged[matched_valid]

    print(f"\nMatched trials: {len(matched_df)}")
    if len(matched_df) > 0:
        print(f"  diag_score: {matched_df['diag_score'].mean():.2f} ± {matched_df['diag_score'].std():.2f}")
        print(f"  original_alignment: {matched_df['original_alignment'].mean():.2f} ± {matched_df['original_alignment'].std():.2f}")

        # Check if they match exactly
        exact_matches = (matched_df['diag_score'] == matched_df['original_alignment']).sum()
        print(f"  Exact matches: {exact_matches}/{len(matched_df)} ({exact_matches/len(matched_df)*100:.1f}%)")

        if exact_matches / len(matched_df) > 0.95:
            print("\n  ✓ MATCH! diag_score = alignment from ORIGINAL extraction")
        else:
            print(f"\n  ✗ NO MATCH. Only {exact_matches/len(matched_df)*100:.1f}% match exactly")

            # Show some examples where they differ
            print("\n  Examples where they differ:")
            diff_df = matched_df[matched_df['diag_score'] != matched_df['original_alignment']].head(5)
            for idx, row in diff_df.iterrows():
                print(f"    Trial {row['run_index']}: diag_score={row['diag_score']}, original_alignment={row['original_alignment']}")


def test_baseline_size_derangements():
    """Test if baseline_size represents derangements (permutations excluding identity)."""
    print("\n" + "="*80)
    print("HYPOTHESIS 3: baseline_size = derangements (pool size - 1)")
    print("="*80)

    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )

    print("\nDerangements: permutations that don't map any element to itself")
    print("For permutation testing, you often exclude the identity permutation")
    print()

    for condition in phase1_perm['condition'].unique():
        cond_df = phase1_perm[phase1_perm['condition'] == condition]
        total_trials = len(cond_df)
        baseline = cond_df['baseline_size'].mode().values[0]

        print(f"{condition}:")
        print(f"  Total trials: {total_trials}")
        print(f"  baseline_size: {baseline}")
        print(f"  Relationship: baseline_size = {total_trials} - 1? {baseline == total_trials - 1}")


def check_string_length_differences():
    """Check if string length differences explain the higher diag_score."""
    print("\n" + "="*80)
    print("INVESTIGATION: String Length Comparison")
    print("="*80)

    original = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')
    enhanced = pd.read_csv(PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv", sep='\t')

    print("\nHypothesis: Original extraction has longer strings → more matches")

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        print(f"\n{condition}:")

        orig_cond = original[original['condition'] == condition]
        enh_cond = enhanced[enhanced['condition'] == condition]

        # Original lengths
        orig_p1_len = orig_cond['phase1_secret_string'].dropna().str.len().mean()
        orig_p2_len = orig_cond['phase2_guessed_string'].dropna().str.len().mean()

        # Enhanced lengths
        enh_p1_len = enh_cond['phase1_true_length'].mean()
        enh_p2_len = enh_cond['phase2_true_length'].mean()

        print(f"  Original extraction:")
        print(f"    Phase 1 length: {orig_p1_len:.1f}")
        print(f"    Phase 2 length: {orig_p2_len:.1f}")
        print(f"  Enhanced extraction:")
        print(f"    Phase 1 length: {enh_p1_len:.1f}")
        print(f"    Phase 2 length: {enh_p2_len:.1f}")


def main():
    """Run deeper investigation."""
    print("="*80)
    print("DEEPER FORENSIC INVESTIGATION")
    print("="*80)
    print()

    test_zero_match_hypothesis()
    test_original_extraction_hypothesis()
    test_baseline_size_derangements()
    check_string_length_differences()

    print("\n" + "="*80)
    print("EVIDENCE SUMMARY")
    print("="*80)
    print()
    print("Check the results above to determine:")
    print("1. Does filtering 0-match trials explain the count difference?")
    print("2. Does using original extraction explain higher diag_score?")
    print("3. Is baseline_size = number_of_trials - 1 (derangements)?")
    print()


if __name__ == "__main__":
    main()
