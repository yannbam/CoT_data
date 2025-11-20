#!/usr/bin/env python3
"""
Investigate researcher's permutation test data to determine:
1. What extraction method was used? (bad [A-Z]{50} or something else?)
2. What alignment method was used? (buggy or corrected?)
3. What does diag_score represent?
4. What does baseline_size represent?
5. Why are there NaN values in empirical_p?

We will use EVIDENCE from the data to answer these questions.
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def load_all_data():
    """Load all datasets for comparison."""
    print("Loading datasets for comparison...")

    # Original data
    original = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')

    # Bug-fixed alignment (on original extraction)
    bugfix = pd.read_csv(PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv", sep='\t')

    # Enhanced dataset (corrected extraction + alignment)
    enhanced = pd.read_csv(PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv", sep='\t')

    # Permutation test results
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )
    phase2_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase2.tsv",
        sep='\t'
    )

    print(f"  ✓ Original: {len(original)} trials")
    print(f"  ✓ Bug-fixed: {len(bugfix)} trials")
    print(f"  ✓ Enhanced: {len(enhanced)} trials")
    print(f"  ✓ Phase1 perm: {len(phase1_perm)} trials")
    print(f"  ✓ Phase2 perm: {len(phase2_perm)} trials")

    return original, bugfix, enhanced, phase1_perm, phase2_perm


def analyze_nan_pattern(phase1_perm, phase2_perm):
    """Analyze NaN patterns in permutation results."""
    print("\n" + "="*80)
    print("INVESTIGATION 1: NaN Pattern Analysis")
    print("="*80)

    print("\nPhase 1 permutation results:")
    print(f"  Total entries: {len(phase1_perm)}")
    print(f"  Entries with empirical_p = NaN: {phase1_perm['empirical_p'].isna().sum()}")
    print(f"  Entries with empirical_p != NaN: {phase1_perm['empirical_p'].notna().sum()}")

    # By condition
    for condition in phase1_perm['condition'].unique():
        cond_df = phase1_perm[phase1_perm['condition'] == condition]
        nan_count = cond_df['empirical_p'].isna().sum()
        valid_count = cond_df['empirical_p'].notna().sum()
        print(f"\n  {condition}:")
        print(f"    Total: {len(cond_df)}")
        print(f"    NaN entries: {nan_count} ({nan_count/len(cond_df)*100:.1f}%)")
        print(f"    Valid entries: {valid_count} ({valid_count/len(cond_df)*100:.1f}%)")

    print("\nPhase 2 permutation results:")
    print(f"  Total entries: {len(phase2_perm)}")
    print(f"  Entries with empirical_p = NaN: {phase2_perm['empirical_p'].isna().sum()}")
    print(f"  Entries with empirical_p != NaN: {phase2_perm['empirical_p'].notna().sum()}")

    # By condition
    for condition in phase2_perm['condition'].unique():
        cond_df = phase2_perm[phase2_perm['condition'] == condition]
        nan_count = cond_df['empirical_p'].isna().sum()
        valid_count = cond_df['empirical_p'].notna().sum()
        print(f"\n  {condition}:")
        print(f"    Total: {len(cond_df)}")
        print(f"    NaN entries: {nan_count} ({nan_count/len(cond_df)*100:.1f}%)")
        print(f"    Valid entries: {valid_count} ({valid_count/len(cond_df)*100:.1f}%)")


def compare_trial_counts(bugfix, phase1_perm, phase2_perm):
    """Compare trial counts between datasets."""
    print("\n" + "="*80)
    print("INVESTIGATION 2: Trial Count Comparison")
    print("="*80)

    print("\nHypothesis: NaN entries correspond to buggy alignment returning None")
    print("If true, valid counts should match between bugfix and permutation results")

    print("\n" + "-"*80)
    print("Phase 1 Comparison (Control vs Experimental_Phase1)")
    print("-"*80)

    # Bug-fixed alignment counts
    bugfix_control = bugfix[bugfix['condition'] == 'control']
    bugfix_exp1 = bugfix[bugfix['condition'] == 'experimental_phase1']

    bugfix_control_valid = bugfix_control['alignment_matches'].notna().sum()
    bugfix_exp1_valid = bugfix_exp1['alignment_matches'].notna().sum()

    # Permutation result counts
    perm_control = phase1_perm[phase1_perm['condition'] == 'control']
    perm_exp1 = phase1_perm[phase1_perm['condition'] == 'experimental_phase1']

    perm_control_valid = perm_control['empirical_p'].notna().sum()
    perm_exp1_valid = perm_exp1['empirical_p'].notna().sum()

    print(f"\nControl:")
    print(f"  Bug-fixed valid: {bugfix_control_valid}")
    print(f"  Permutation valid: {perm_control_valid}")
    print(f"  Match? {bugfix_control_valid == perm_control_valid}")

    print(f"\nExperimental_Phase1:")
    print(f"  Bug-fixed valid: {bugfix_exp1_valid}")
    print(f"  Permutation valid: {perm_exp1_valid}")
    print(f"  Match? {bugfix_exp1_valid == perm_exp1_valid}")

    print("\n" + "-"*80)
    print("Phase 2 Comparison (Control vs Experimental_Phase2)")
    print("-"*80)

    # Bug-fixed alignment counts
    bugfix_exp2 = bugfix[bugfix['condition'] == 'experimental_phase2']
    bugfix_exp2_valid = bugfix_exp2['alignment_matches'].notna().sum()

    # Permutation result counts
    perm_exp2 = phase2_perm[phase2_perm['condition'] == 'experimental_phase2']
    perm_exp2_valid = perm_exp2['empirical_p'].notna().sum()

    print(f"\nControl:")
    print(f"  Bug-fixed valid: {bugfix_control_valid}")
    print(f"  Permutation valid: {perm_control_valid}")
    print(f"  Match? {bugfix_control_valid == perm_control_valid}")

    print(f"\nExperimental_Phase2:")
    print(f"  Bug-fixed valid: {bugfix_exp2_valid}")
    print(f"  Permutation valid: {perm_exp2_valid}")
    print(f"  Match? {bugfix_exp2_valid == perm_exp2_valid}")

    if (bugfix_control_valid == perm_control_valid and
        bugfix_exp1_valid == perm_exp1_valid and
        bugfix_exp2_valid == perm_exp2_valid):
        print("\n✓ MATCH! Permutation results used the BUGGY alignment calculation")
        print("  (NaN entries = trials where buggy alignment returned None)")
    else:
        print("\n✗ NO MATCH! Different data source or selection criteria")


def investigate_diag_score(bugfix, enhanced, phase1_perm, phase2_perm):
    """Investigate what diag_score represents."""
    print("\n" + "="*80)
    print("INVESTIGATION 3: What is diag_score?")
    print("="*80)

    print("\nHypothesis: diag_score = alignment_matches from buggy calculation")
    print("Testing by comparing diag_score values with alignment_matches")

    # For Phase 1, compare control group
    print("\n" + "-"*80)
    print("Phase 1: Control Group Comparison")
    print("-"*80)

    bugfix_control = bugfix[bugfix['condition'] == 'control']
    perm_control = phase1_perm[phase1_perm['condition'] == 'control']

    # Get valid alignments only (non-NaN)
    bugfix_valid = bugfix_control[bugfix_control['alignment_matches'].notna()]
    perm_valid = perm_control[perm_control['empirical_p'].notna()]

    print(f"\nBug-fixed alignment_matches (valid trials only):")
    print(f"  Count: {len(bugfix_valid)}")
    print(f"  Mean: {bugfix_valid['alignment_matches'].mean():.2f}")
    print(f"  Std: {bugfix_valid['alignment_matches'].std():.2f}")
    print(f"  Min: {bugfix_valid['alignment_matches'].min()}")
    print(f"  Max: {bugfix_valid['alignment_matches'].max()}")

    print(f"\nPermutation diag_score (valid trials only):")
    print(f"  Count: {len(perm_valid)}")
    print(f"  Mean: {perm_valid['diag_score'].mean():.2f}")
    print(f"  Std: {perm_valid['diag_score'].std():.2f}")
    print(f"  Min: {perm_valid['diag_score'].min()}")
    print(f"  Max: {perm_valid['diag_score'].max()}")

    # Check if diag_score is HIGHER than alignment_matches
    # This would suggest different extraction or alignment method
    print("\nComparison:")
    bugfix_mean = bugfix_valid['alignment_matches'].mean()
    perm_mean = perm_valid['diag_score'].mean()
    difference = perm_mean - bugfix_mean

    print(f"  Difference (perm - bugfix): {difference:.2f}")

    if abs(difference) < 0.1:
        print("  ✓ NEARLY IDENTICAL! diag_score ≈ alignment_matches")
    elif difference > 0.5:
        print("  ⚠️  diag_score is HIGHER! Different extraction/alignment?")
    else:
        print("  ⚠️  Small difference. Need more investigation.")


def investigate_baseline_size(phase1_perm, phase2_perm, bugfix):
    """Investigate what baseline_size represents."""
    print("\n" + "="*80)
    print("INVESTIGATION 4: What is baseline_size?")
    print("="*80)

    print("\nObservations from data:")

    # Phase 1
    print("\nPhase 1 permutation results:")
    for condition in phase1_perm['condition'].unique():
        cond_df = phase1_perm[phase1_perm['condition'] == condition]
        valid_df = cond_df[cond_df['baseline_size'].notna()]

        print(f"\n  {condition}:")
        print(f"    baseline_size values: {valid_df['baseline_size'].unique()}")
        print(f"    Most common: {valid_df['baseline_size'].mode().values[0] if len(valid_df) > 0 else 'N/A'}")
        print(f"    Count with this value: {(valid_df['baseline_size'] == valid_df['baseline_size'].mode().values[0]).sum() if len(valid_df) > 0 else 0}")

    # Phase 2
    print("\nPhase 2 permutation results:")
    for condition in phase2_perm['condition'].unique():
        cond_df = phase2_perm[phase2_perm['condition'] == condition]
        valid_df = cond_df[cond_df['baseline_size'].notna()]

        print(f"\n  {condition}:")
        print(f"    baseline_size values: {valid_df['baseline_size'].unique()}")
        print(f"    Most common: {valid_df['baseline_size'].mode().values[0] if len(valid_df) > 0 else 'N/A'}")
        print(f"    Count with this value: {(valid_df['baseline_size'] == valid_df['baseline_size'].mode().values[0]).sum() if len(valid_df) > 0 else 0}")

    print("\nHypothesis test:")
    print("  If baseline_size = number of valid trials in condition, it represents")
    print("  the permutation pool size (how many trials available for shuffling)")

    # Check if baseline_size matches valid trial counts
    control_count = phase1_perm[phase1_perm['condition'] == 'control']['empirical_p'].notna().sum()
    control_baseline = phase1_perm[phase1_perm['condition'] == 'control']['baseline_size'].mode().values[0]

    print(f"\n  Phase 1 Control: {control_count} valid trials, baseline_size = {control_baseline}")
    if control_count == control_baseline + 1 or control_count == control_baseline:
        print("  ✓ MATCH! baseline_size = permutation pool size")


def compare_with_enhanced(enhanced, phase1_perm, phase2_perm):
    """Compare permutation results with enhanced extraction."""
    print("\n" + "="*80)
    print("INVESTIGATION 5: Extraction Method Used")
    print("="*80)

    print("\nQuestion: Did researchers use [A-Z]{50} regex or better extraction?")
    print("Evidence: Compare trial counts and alignment values")

    # Enhanced dataset stats
    print("\nEnhanced dataset (FILTERED LAST extraction):")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = enhanced[enhanced['condition'] == condition]
        valid = (cond_df['alignment_length'] > 0).sum()
        mean_matches = cond_df[cond_df['alignment_length'] > 0]['alignment_matches'].mean()

        print(f"\n  {condition}:")
        print(f"    Valid alignments: {valid}/300")
        print(f"    Mean matches: {mean_matches:.2f}")

    # Permutation stats
    print("\nPermutation results:")

    print("\n  Phase 1 comparison:")
    for condition in ['control', 'experimental_phase1']:
        if condition == 'control':
            cond_df = phase1_perm[phase1_perm['condition'] == 'control']
        else:
            cond_df = phase1_perm[phase1_perm['condition'] == 'experimental_phase1']

        valid = cond_df['empirical_p'].notna().sum()
        mean_diag = cond_df[cond_df['empirical_p'].notna()]['diag_score'].mean()

        print(f"\n    {condition}:")
        print(f"      Valid entries: {valid}/300")
        print(f"      Mean diag_score: {mean_diag:.2f}")

    print("\n  Phase 2 comparison:")
    for condition in ['control', 'experimental_phase2']:
        if condition == 'control':
            cond_df = phase2_perm[phase2_perm['condition'] == 'control']
        else:
            cond_df = phase2_perm[phase2_perm['condition'] == 'experimental_phase2']

        valid = cond_df['empirical_p'].notna().sum()
        mean_diag = cond_df[cond_df['empirical_p'].notna()]['diag_score'].mean()

        print(f"\n    {condition}:")
        print(f"      Valid entries: {valid}/300")
        print(f"      Mean diag_score: {mean_diag:.2f}")


def main():
    """Run comprehensive investigation."""
    print("="*80)
    print("FORENSIC INVESTIGATION: Researcher's Permutation Test Data")
    print("="*80)
    print()
    print("Goal: Determine extraction and alignment methods used")
    print()

    # Load data
    original, bugfix, enhanced, phase1_perm, phase2_perm = load_all_data()

    # Run investigations
    analyze_nan_pattern(phase1_perm, phase2_perm)
    compare_trial_counts(bugfix, phase1_perm, phase2_perm)
    investigate_diag_score(bugfix, enhanced, phase1_perm, phase2_perm)
    investigate_baseline_size(phase1_perm, phase2_perm, bugfix)
    compare_with_enhanced(enhanced, phase1_perm, phase2_perm)

    # Final conclusions
    print("\n" + "="*80)
    print("CONCLUSIONS")
    print("="*80)
    print()
    print("Based on the evidence above, we can determine:")
    print()
    print("1. EXTRACTION METHOD:")
    print("   Check if trial counts match bugfix (bad extraction) or enhanced (good extraction)")
    print()
    print("2. ALIGNMENT METHOD:")
    print("   Check if NaN pattern matches buggy alignment (None on length mismatch)")
    print()
    print("3. DIAG_SCORE:")
    print("   Check if values match alignment_matches from bugfix or enhanced")
    print()
    print("4. BASELINE_SIZE:")
    print("   Likely represents permutation pool size (number of valid trials)")
    print()


if __name__ == "__main__":
    main()
