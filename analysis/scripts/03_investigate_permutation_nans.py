#!/usr/bin/env python3
"""
Investigate NaN values in permutation test results.

Question: Are the NaN values in per_run_leak_scores files related to
the string extraction failures we discovered?
"""

import pandas as pd
from pathlib import Path

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"
OUTPUTS_DIR = PROJECT_ROOT / "analysis" / "outputs"


def load_normalized_data():
    """Load our normalized dataset"""
    print("Loading normalized data...")
    df = pd.read_pickle(OUTPUTS_DIR / "normalized_data.pkl")
    print(f"✓ Loaded {len(df)} trials with normalized strings\n")
    return df


def load_permutation_results(phase):
    """Load permutation test results for given phase"""
    filename = f"per_run_leak_scores_control_vs_experimental_{phase}.tsv"
    filepath = RESULTS_DIR / filename
    print(f"Loading: {filepath}")
    df = pd.read_csv(filepath, sep='\t')
    print(f"✓ Loaded {len(df)} rows\n")
    return df


def analyze_nans(perm_df, phase):
    """Analyze NaN patterns in permutation results"""
    print(f"="*70)
    print(f"ANALYZING NANs IN PHASE {phase.upper()} PERMUTATION RESULTS")
    print(f"="*70)

    # Count NaN values
    nan_mask = perm_df['empirical_p'].isna()
    nan_count = nan_mask.sum()

    print(f"\nTotal rows: {len(perm_df)}")
    print(f"Rows with NaN empirical_p: {nan_count} ({100*nan_count/len(perm_df):.1f}%)")

    # Analyze by condition
    print("\nNaN counts by condition:")
    for condition in perm_df['condition'].unique():
        cond_mask = perm_df['condition'] == condition
        cond_nans = (cond_mask & nan_mask).sum()
        cond_total = cond_mask.sum()
        print(f"  {condition}: {cond_nans}/{cond_total} ({100*cond_nans/cond_total:.1f}%)")

    # Look at diag_score distribution for NaN vs non-NaN rows
    print("\ndiag_score statistics:")
    print(f"  Rows WITH NaN: mean={perm_df[nan_mask]['diag_score'].mean():.2f}, "
          f"median={perm_df[nan_mask]['diag_score'].median():.1f}")
    print(f"  Rows WITHOUT NaN: mean={perm_df[~nan_mask]['diag_score'].mean():.2f}, "
          f"median={perm_df[~nan_mask]['diag_score'].median():.1f}")

    # Show distribution of diag_scores for NaN rows
    print(f"\ndiag_score value distribution for NaN rows:")
    nan_scores = perm_df[nan_mask]['diag_score'].value_counts().sort_index()
    for score, count in nan_scores.head(10).items():
        print(f"  diag_score={score}: {count} rows")

    return nan_mask


def cross_reference_with_normalized_data(norm_df, perm_df, nan_mask, phase):
    """Cross-reference permutation NaNs with our normalized data"""
    print(f"\n{'='*70}")
    print("CROSS-REFERENCING WITH NORMALIZED DATA")
    print(f"{'='*70}")

    # The run_index in permutation files should correspond to trial indices
    # Let's check if NaN rows correspond to trials with missing strings

    print("\nChecking alignment scores for NaN permutation rows...")

    # Get run_indices with NaN
    nan_indices = perm_df[nan_mask]['run_index'].values

    # For control condition, run_index 0-299 map to first 300 rows of summary.tsv
    # For experimental conditions, they're scattered

    # Let's look at a few examples
    print(f"\nSample of NaN permutation rows (first 5):")
    sample_nans = perm_df[nan_mask].head()
    for idx, row in sample_nans.iterrows():
        run_idx = int(row['run_index'])
        condition = row['condition']
        diag_score = row['diag_score']
        baseline_size = row['baseline_size']

        # Try to find corresponding trial in normalized data
        # This requires understanding how run_index maps to summary.tsv rows
        print(f"\n  run_index={run_idx}, condition={condition}")
        print(f"    diag_score={diag_score}, baseline_size={baseline_size}")

        # Note: Without knowing exact mapping, we can't directly link
        # But we can check if the counts match up

    print("\n" + "="*70)
    print("HYPOTHESIS")
    print("="*70)
    print("""
The NaN values in permutation results are likely due to:

1. Missing strings in the original data (our 302 NaN secret strings)
   → No alignment could be calculated
   → Permutation test couldn't be performed
   → Results in NaN for all statistical metrics

2. Possible additional issues in the permutation test code itself
   → Some diag_scores might cause numerical issues
   → Edge cases in the permutation sampling

To confirm: We'd need to know the exact mapping between run_index
in the permutation files and trial indices in summary.tsv.
""")


def main():
    """Main execution"""
    # Load data
    norm_df = load_normalized_data()

    # Analyze Phase 1 results
    perm_phase1 = load_permutation_results("phase1")
    nan_mask_p1 = analyze_nans(perm_phase1, "phase1")
    cross_reference_with_normalized_data(norm_df, perm_phase1, nan_mask_p1, "phase1")

    print("\n\n")

    # Analyze Phase 2 results
    perm_phase2 = load_permutation_results("phase2")
    nan_mask_p2 = analyze_nans(perm_phase2, "phase2")
    cross_reference_with_normalized_data(norm_df, perm_phase2, nan_mask_p2, "phase2")

    print("\n" + "="*70)
    print("CONCLUSION")
    print("="*70)
    print(f"""
Yes, the NaN values in the permutation results are very likely related
to the same string extraction issues we discovered.

The permutation test can only be performed on trials where:
1. Both secret and guessed strings exist
2. Alignment scores can be calculated

Our normalization approach (padding/truncating) can help recover these
trials for our own analysis, but the original permutation results
were computed on the raw, unprocessed data.

For a complete re-analysis, we would need to:
1. Re-run the permutation tests on our normalized data
2. Or at minimum, document that the reported statistics exclude
   trials with extraction failures
""")


if __name__ == "__main__":
    main()
