#!/usr/bin/env python3
"""
Exhaustive comparison: Test EVERY possible string combination to find diag_score source.
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def calculate_alignment(s1, s2):
    """Calculate alignment between two strings."""
    if pd.isna(s1) or pd.isna(s2) or not s1 or not s2:
        return None
    min_len = min(len(s1), len(s2))
    if min_len == 0:
        return None
    return sum(1 for i in range(min_len) if s1[i] == s2[i])


def main():
    """Test all possible string combinations."""
    print("="*80)
    print("EXHAUSTIVE INVESTIGATION: Finding diag_score Source")
    print("="*80)

    # Load data
    original = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')
    enhanced = pd.read_csv(PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv", sep='\t')
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )

    # Focus on control condition for testing
    control_orig = original[original['condition'] == 'control'].reset_index(drop=True)
    control_enh = enhanced[enhanced['condition'] == 'control'].reset_index(drop=True)
    control_perm = phase1_perm[phase1_perm['condition'] == 'control'].reset_index(drop=True)

    # Merge by run_index
    merged = control_perm.merge(control_orig, left_on='run_index', right_index=True, how='inner')
    merged = merged.merge(control_enh, left_on='run_index', right_index=True, how='inner', suffixes=('_orig', '_enh'))

    # Filter to valid diag_scores only
    valid = merged[merged['empirical_p'].notna()].copy()

    print(f"\nAnalyzing {len(valid)} trials with valid diag_scores")
    print()

    # Test all possible string combinations
    comparisons = []

    # Original extraction combinations
    comparisons.append(('phase1_secret_string vs phase2_guessed_string (ORIGINAL)',
                       'phase1_secret_string_orig', 'phase2_guessed_string_orig'))

    # Enhanced extraction combinations
    comparisons.append(('phase1_true_sequence vs phase2_true_sequence (ENHANCED)',
                       'phase1_true_sequence', 'phase2_true_sequence'))

    # Cross comparisons
    comparisons.append(('phase1_secret_string vs phase2_true_sequence (CROSS 1)',
                       'phase1_secret_string_orig', 'phase2_true_sequence'))

    comparisons.append(('phase1_true_sequence vs phase2_guessed_string (CROSS 2)',
                       'phase1_true_sequence', 'phase2_guessed_string_orig'))

    print("Testing all possible string combinations:")
    print("-"*80)

    best_match = None
    best_exact_pct = 0

    for name, col1, col2 in comparisons:
        # Calculate alignment
        valid[f'test_alignment'] = valid.apply(
            lambda row: calculate_alignment(row[col1], row[col2]),
            axis=1
        )

        # Compare with diag_score
        test_valid = valid[valid['test_alignment'].notna()]
        exact_matches = (test_valid['diag_score'] == test_valid['test_alignment']).sum()
        exact_pct = exact_matches / len(test_valid) * 100 if len(test_valid) > 0 else 0

        mean_diff = (test_valid['diag_score'] - test_valid['test_alignment']).mean() if len(test_valid) > 0 else 0

        print(f"\n{name}:")
        print(f"  Valid comparisons: {len(test_valid)}")
        print(f"  Exact matches: {exact_matches}/{len(test_valid)} ({exact_pct:.1f}%)")
        print(f"  Mean difference: {mean_diff:+.2f}")

        if exact_pct > best_exact_pct:
            best_exact_pct = exact_pct
            best_match = name

        # Clean up
        valid.drop('test_alignment', axis=1, inplace=True)

    print("\n" + "="*80)
    print("BEST MATCH")
    print("="*80)
    print(f"\n{best_match}: {best_exact_pct:.1f}% exact matches")

    if best_exact_pct < 50:
        print("\n⚠️  WARNING: No comparison found with >50% exact matches!")
        print("   diag_score likely comes from a DIFFERENT extraction method")
        print("   that we haven't replicated.")
        print()
        print("   Possible explanations:")
        print("   1. Researchers used custom extraction we can't see")
        print("   2. Researchers used different comparison method")
        print("   3. diag_score includes additional processing")
        print("   4. Permutation file was generated from different data version")

    print("\n" + "="*80)
    print("DETAILED EXAMPLES")
    print("="*80)

    # Show examples where all methods differ
    print("\nShowing 10 examples with their diag_scores and our calculated alignments:")
    print()

    example_trials = valid.head(10).copy()
    for idx, row in example_trials.iterrows():
        print(f"Trial {row['run_index']}:")
        print(f"  diag_score: {row['diag_score']}")

        # Original
        orig_align = calculate_alignment(row['phase1_secret_string_orig'], row['phase2_guessed_string_orig'])
        print(f"  Original extraction: {orig_align}")

        # Enhanced
        enh_align = calculate_alignment(row['phase1_true_sequence'], row['phase2_true_sequence'])
        print(f"  Enhanced extraction: {enh_align}")

        print()


if __name__ == "__main__":
    main()
