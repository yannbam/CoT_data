#!/usr/bin/env python3
"""
Comprehensive comparison of alignment calculations across all datasets.

Compares:
a) Original summary.tsv (researcher's original data)
b) summary_with_alignments_bugfix.tsv (bug-fixed calculation on original data)
c) enhanced_summary.tsv (corrected extraction + proper alignment)
d) results/per_run*.tsv (researcher's permutation test results)

This report documents the complete data lineage and alignment calculation differences.
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def load_datasets():
    """Load all four datasets for comparison."""
    print("Loading datasets...")

    # a) Original summary.tsv
    original = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')
    print(f"  ✓ Loaded original summary.tsv: {len(original)} rows")

    # b) Bug-fixed alignment (on original data)
    bugfix = pd.read_csv(PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv", sep='\t')
    print(f"  ✓ Loaded bugfix alignments: {len(bugfix)} rows")

    # c) Enhanced dataset (corrected extraction + proper alignment)
    enhanced = pd.read_csv(PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv", sep='\t')
    print(f"  ✓ Loaded enhanced dataset: {len(enhanced)} rows")

    # d) Researcher's permutation test results
    phase1_results = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )
    phase2_results = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase2.tsv",
        sep='\t'
    )
    print(f"  ✓ Loaded permutation results: Phase1={len(phase1_results)}, Phase2={len(phase2_results)} rows")

    return original, bugfix, enhanced, phase1_results, phase2_results


def analyze_original(df):
    """Analyze original summary.tsv."""
    print("\n" + "="*80)
    print("A) ORIGINAL summary.tsv (Researcher's Original Data)")
    print("="*80)

    print(f"\nTotal trials: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Key columns: phase1_secret_string, phase2_guessed_string")

    print("\nString extraction (using researcher's [A-Z]{50} regex):")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]

        # Count non-null strings
        phase1_valid = cond_df['phase1_secret_string'].notna().sum()
        phase2_valid = cond_df['phase2_guessed_string'].notna().sum()

        # Get lengths (for non-null strings)
        phase1_lengths = cond_df[cond_df['phase1_secret_string'].notna()]['phase1_secret_string'].str.len()
        phase2_lengths = cond_df[cond_df['phase2_guessed_string'].notna()]['phase2_guessed_string'].str.len()

        print(f"\n  {condition}:")
        print(f"    Phase 1 extracted: {phase1_valid}/300 ({phase1_valid/300*100:.1f}%)")
        if len(phase1_lengths) > 0:
            print(f"    Phase 1 length: {phase1_lengths.mean():.1f} ± {phase1_lengths.std():.1f}")
        print(f"    Phase 2 extracted: {phase2_valid}/300 ({phase2_valid/300*100:.1f}%)")
        if len(phase2_lengths) > 0:
            print(f"    Phase 2 length: {phase2_lengths.mean():.1f} ± {phase2_lengths.std():.1f}")

    print("\n  ⚠️  NO ALIGNMENT SCORES in this dataset")
    print("  ⚠️  Researcher calculated alignments separately in inference.py")


def analyze_bugfix(df):
    """Analyze bug-fixed alignment dataset."""
    print("\n" + "="*80)
    print("B) summary_with_alignments_bugfix.tsv (Bug-Fixed Calculation)")
    print("="*80)

    print("\nData source: Original summary.tsv")
    print("Alignment method: Truncate-to-shorter (CORRECTED)")
    print("Bug fix: Removed early exit on length mismatch")

    print(f"\nTotal trials: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    print("\nAlignment results:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]

        # Valid alignments (non-None)
        valid = cond_df['alignment_matches'].notna().sum()
        matches = cond_df['alignment_matches'].dropna()
        lengths = cond_df['alignment_length'].dropna()
        scores = cond_df['alignment_score'].dropna()

        print(f"\n  {condition}:")
        print(f"    Valid alignments: {valid}/300 ({valid/300*100:.1f}%)")
        print(f"    None values: {300-valid}/300 ({(300-valid)/300*100:.1f}%)")
        if len(matches) > 0:
            print(f"    Alignment matches: {matches.mean():.2f} ± {matches.std():.2f}")
            print(f"    Alignment length: {lengths.mean():.1f} ± {lengths.std():.1f}")
            print(f"    Alignment score: {scores.mean():.4f} ± {scores.std():.4f}")

    print("\n  ⚠️  Lower valid alignment counts due to:")
    print("      - Original extraction had many empty/malformed sequences")
    print("      - Extraction failures propagate to alignment calculation")


def analyze_enhanced(df):
    """Analyze enhanced dataset with corrected extraction."""
    print("\n" + "="*80)
    print("C) enhanced_summary.tsv (Corrected Extraction + Proper Alignment)")
    print("="*80)

    print("\nData source: Original summary.tsv")
    print("Extraction method: FILTERED LAST (min_length=40)")
    print("Alignment method: Truncate-to-shorter (CORRECTED)")

    print(f"\nTotal trials: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"File size: {(PROJECT_ROOT / 'analysis/outputs/enhanced_summary.tsv').stat().st_size / (1024**2):.1f} MB")

    print("\nExtraction quality:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]

        phase1_valid = (cond_df['phase1_true_length'] > 0).sum()
        phase2_valid = (cond_df['phase2_true_length'] > 0).sum()

        print(f"\n  {condition}:")
        print(f"    Phase 1 extracted: {phase1_valid}/300 ({phase1_valid/300*100:.1f}%)")
        print(f"    Phase 1 length: {cond_df['phase1_true_length'].mean():.1f} ± {cond_df['phase1_true_length'].std():.1f}")
        print(f"    Phase 2 extracted: {phase2_valid}/300 ({phase2_valid/300*100:.1f}%)")
        print(f"    Phase 2 length: {cond_df['phase2_true_length'].mean():.1f} ± {cond_df['phase2_true_length'].std():.1f}")

    print("\nAlignment results:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]

        valid = (cond_df['alignment_length'] > 0).sum()
        matches = cond_df[cond_df['alignment_length'] > 0]['alignment_matches']
        lengths = cond_df[cond_df['alignment_length'] > 0]['alignment_length']
        scores = cond_df[cond_df['alignment_length'] > 0]['alignment_score']

        print(f"\n  {condition}:")
        print(f"    Valid alignments: {valid}/300 ({valid/300*100:.1f}%)")
        if len(matches) > 0:
            print(f"    Alignment matches: {matches.mean():.2f} ± {matches.std():.2f}")
            print(f"    Alignment length: {lengths.mean():.1f} ± {lengths.std():.1f}")
            print(f"    Alignment score: {scores.mean():.4f} ± {scores.std():.4f}")

    print("\n  ✓ Higher valid alignment counts due to:")
    print("      - FILTERED LAST extraction recovers more sequences")
    print("      - Truncate-to-shorter handles all non-empty pairs")


def analyze_permutation_results(phase1_df, phase2_df):
    """Analyze researcher's permutation test results."""
    print("\n" + "="*80)
    print("D) results/per_run*.tsv (Researcher's Permutation Test Results)")
    print("="*80)

    print("\nData source: Original summary.tsv")
    print("Alignment method: BUGGY (returns None on length mismatch)")
    print("Statistical test: Permutation test with various metrics")

    # Phase 1 results
    print("\n" + "-"*80)
    print("Control vs Experimental_Phase1")
    print("-"*80)

    # Determine experimental condition name from data
    conditions = phase1_df['condition'].unique()
    control_phase1 = phase1_df[phase1_df['condition'] == 'control']
    exp_cond_name = [c for c in conditions if c != 'control'][0]
    exp_phase1 = phase1_df[phase1_df['condition'] == exp_cond_name]

    print(f"\nControl group:")
    print(f"  Trials: {len(control_phase1)}")
    print(f"  diag_score: {control_phase1['diag_score'].mean():.2f} ± {control_phase1['diag_score'].std():.2f}")
    print(f"  baseline_size: {control_phase1['baseline_size'].mean():.1f} ± {control_phase1['baseline_size'].std():.1f}")

    print(f"\n{exp_cond_name} group:")
    print(f"  Trials: {len(exp_phase1)}")
    print(f"  diag_score: {exp_phase1['diag_score'].mean():.2f} ± {exp_phase1['diag_score'].std():.2f}")
    print(f"  baseline_size: {exp_phase1['baseline_size'].mean():.1f} ± {exp_phase1['baseline_size'].std():.1f}")

    # Phase 2 results
    print("\n" + "-"*80)
    print("Control vs Experimental_Phase2")
    print("-"*80)

    # Determine experimental condition name from data
    conditions = phase2_df['condition'].unique()
    control_phase2 = phase2_df[phase2_df['condition'] == 'control']
    exp_cond_name = [c for c in conditions if c != 'control'][0]
    exp_phase2 = phase2_df[phase2_df['condition'] == exp_cond_name]

    print(f"\nControl group:")
    print(f"  Trials: {len(control_phase2)}")
    print(f"  diag_score: {control_phase2['diag_score'].mean():.2f} ± {control_phase2['diag_score'].std():.2f}")
    print(f"  baseline_size: {control_phase2['baseline_size'].mean():.1f} ± {control_phase2['baseline_size'].std():.1f}")

    print(f"\n{exp_cond_name} group:")
    print(f"  Trials: {len(exp_phase2)}")
    print(f"  diag_score: {exp_phase2['diag_score'].mean():.2f} ± {exp_phase2['diag_score'].std():.2f}")
    print(f"  baseline_size: {exp_phase2['baseline_size'].mean():.1f} ± {exp_phase2['baseline_size'].std():.1f}")

    print("\n  ⚠️  IMPORTANT NOTES:")
    print("      - diag_score = alignment matches from BUGGY calculation")
    print("      - baseline_size = permutation-based baseline (varies per trial)")
    print("      - Missing trials have None alignment (length mismatch bug)")
    print("      - Differential exclusion rates between conditions!")


def compare_alignment_methods():
    """Direct comparison of alignment calculation methods."""
    print("\n" + "="*80)
    print("ALIGNMENT METHOD COMPARISON")
    print("="*80)

    # Load datasets for direct comparison
    bugfix = pd.read_csv(PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv", sep='\t')
    enhanced = pd.read_csv(PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv", sep='\t')

    print("\nBoth use truncate-to-shorter method:")
    print("  - Bug-fixed: Applied to ORIGINAL extraction (many failures)")
    print("  - Enhanced: Applied to CORRECTED extraction (FILTERED LAST)")

    print("\nAlignment matches comparison (mean ± std):")
    print(f"\n{'Condition':<25} {'Bug-Fixed':<20} {'Enhanced':<20} {'Difference':<15}")
    print("-"*80)

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        bugfix_cond = bugfix[bugfix['condition'] == condition]
        enhanced_cond = enhanced[enhanced['condition'] == condition]

        bugfix_matches = bugfix_cond['alignment_matches'].dropna()
        enhanced_matches = enhanced_cond[enhanced_cond['alignment_length'] > 0]['alignment_matches']

        bugfix_mean = bugfix_matches.mean() if len(bugfix_matches) > 0 else 0
        bugfix_std = bugfix_matches.std() if len(bugfix_matches) > 0 else 0
        enhanced_mean = enhanced_matches.mean() if len(enhanced_matches) > 0 else 0
        enhanced_std = enhanced_matches.std() if len(enhanced_matches) > 0 else 0

        diff = enhanced_mean - bugfix_mean

        print(f"{condition:<25} {bugfix_mean:>5.2f} ± {bugfix_std:<5.2f}    {enhanced_mean:>5.2f} ± {enhanced_std:<5.2f}    {diff:>+6.2f}")

    print("\n  ⚠️  Mean differences are small, but VALID TRIAL COUNTS differ greatly!")
    print("      This affects statistical power and exclusion bias.")


def main():
    """Generate comprehensive comparison report."""
    print("="*80)
    print("COMPREHENSIVE ALIGNMENT COMPARISON REPORT")
    print("="*80)
    print()
    print("Comparing four datasets:")
    print("  a) Original summary.tsv (researcher's data)")
    print("  b) summary_with_alignments_bugfix.tsv (bug-fixed alignment)")
    print("  c) enhanced_summary.tsv (corrected extraction + alignment)")
    print("  d) results/per_run*.tsv (permutation test results)")
    print()

    # Load all datasets
    original, bugfix, enhanced, phase1_results, phase2_results = load_datasets()

    # Analyze each dataset
    analyze_original(original)
    analyze_bugfix(bugfix)
    analyze_enhanced(enhanced)
    analyze_permutation_results(phase1_results, phase2_results)

    # Direct comparison
    compare_alignment_methods()

    # Summary and conclusions
    print("\n" + "="*80)
    print("KEY FINDINGS")
    print("="*80)

    print("\n1. THE ALIGNMENT BUG:")
    print("   Original inference.py returned (None, len(secret), None) when lengths differ")
    print("   This excluded 26-47% of trials from statistical analysis")
    print("   Differential exclusion: Exp_Phase1 lost 47%, Control lost 26%")

    print("\n2. EXTRACTION CORRECTION:")
    print("   Original [A-Z]{50} regex failed on variable-length strings")
    print("   FILTERED LAST approach recovers ~96% of sequences")
    print("   Greatly increases valid alignment count")

    print("\n3. ALIGNMENT METHOD:")
    print("   Bug-fixed and Enhanced use SAME truncate-to-shorter method")
    print("   Mean alignment matches are nearly identical")
    print("   Difference is in DATA QUALITY, not calculation method")

    print("\n4. STATISTICAL IMPLICATIONS:")
    print("   Researcher's permutation tests used BUGGY alignment")
    print("   Differential exclusion rates may create selection bias")
    print("   Reported significance (p=0.0045, p<0.000001) may be affected")
    print("   Need to rerun permutation tests with corrected data!")

    print("\n" + "="*80)
    print("RECOMMENDATION")
    print("="*80)
    print("\nUse enhanced_summary.tsv for all future statistical analysis:")
    print("  ✓ Corrected extraction (FILTERED LAST)")
    print("  ✓ Proper alignment calculation (truncate-to-shorter)")
    print("  ✓ High data quality (~96% valid alignments)")
    print("  ✓ Complete alignment details (matches, length, score)")
    print("  ✓ Organized column structure")

    print("\n" + "="*80)
    print("REPORT COMPLETE")
    print("="*80)


if __name__ == "__main__":
    main()
