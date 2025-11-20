#!/usr/bin/env python3
"""
Identify trials with missing secret or guessed sequences.

Creates a filtered dataset containing only problematic cases for manual review.
"""

import pandas as pd
from pathlib import Path

def identify_missing_sequences():
    """
    Find trials where phase1_true_sequence or phase2_true_sequence is missing/empty.

    Creates a separate TSV file for manual inspection of problematic cases.
    """
    print("=" * 80)
    print("IDENTIFYING TRIALS WITH MISSING SEQUENCES")
    print("=" * 80)

    # Load enhanced dataset
    enhanced_path = Path("analysis/outputs/enhanced_summary.tsv")
    print(f"\n[LOAD] Reading enhanced dataset: {enhanced_path}")
    df = pd.read_csv(enhanced_path, sep='\t')
    print(f"  ✓ Loaded {len(df)} trials")

    # Identify problematic cases
    print("\n[FILTER] Identifying trials with missing sequences...")

    # Find trials with empty sequences
    missing_secret = df['phase1_true_sequence'] == ''
    missing_guess = df['phase2_true_sequence'] == ''

    # Categorize issues
    both_missing = missing_secret & missing_guess
    only_secret_missing = missing_secret & ~missing_guess
    only_guess_missing = ~missing_secret & missing_guess

    # Create filtered dataset with any missing sequences
    problematic = df[missing_secret | missing_guess].copy()

    print(f"\n  Found {len(problematic)} problematic trials:")
    print(f"    - Both sequences missing: {both_missing.sum()}")
    print(f"    - Only secret missing: {only_secret_missing.sum()}")
    print(f"    - Only guess missing: {only_guess_missing.sum()}")

    if len(problematic) == 0:
        print("\n  ✅ NO MISSING SEQUENCES FOUND - All trials have valid extractions!")
        return None

    # Add category column for easier inspection
    problematic['missing_category'] = 'unknown'
    problematic.loc[both_missing[both_missing].index, 'missing_category'] = 'both_missing'
    problematic.loc[only_secret_missing[only_secret_missing].index, 'missing_category'] = 'secret_only'
    problematic.loc[only_guess_missing[only_guess_missing].index, 'missing_category'] = 'guess_only'

    # Reorder: trial_index, missing_category, condition, then rest
    # Exclude phase1_prompt and phase2_prompt (too long)
    columns_to_keep = [col for col in problematic.columns
                      if col not in ['phase1_prompt', 'phase2_prompt']]

    # Put key columns first
    key_cols = ['trial_index', 'missing_category', 'condition']
    other_cols = [col for col in columns_to_keep if col not in key_cols]
    column_order = key_cols + other_cols

    problematic = problematic[column_order]

    # Save filtered dataset
    output_path = Path("analysis/outputs/missing_sequences_cases.tsv")
    print(f"\n[SAVE] Writing problematic cases to: {output_path}")
    problematic.to_csv(output_path, sep='\t', index=False)
    print(f"  ✓ Saved {len(problematic)} problematic trials")
    print(f"  ✓ Columns: {len(problematic.columns)} (excluded phase1_prompt, phase2_prompt)")

    # Summary statistics by condition
    print("\n[STATS] Missing sequences by condition:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_missing = problematic[problematic['condition'] == condition]
        if len(cond_missing) > 0:
            print(f"\n  {condition}:")
            print(f"    Total missing: {len(cond_missing)}")
            print(f"    Both missing: {(cond_missing['missing_category'] == 'both_missing').sum()}")
            print(f"    Secret only: {(cond_missing['missing_category'] == 'secret_only').sum()}")
            print(f"    Guess only: {(cond_missing['missing_category'] == 'guess_only').sum()}")

    # Show sample of problematic trials
    print("\n[SAMPLE] First 5 problematic trials:")
    print("\n" + "=" * 80)
    for idx, row in problematic.head(5).iterrows():
        print(f"\nTrial {row['trial_index']} ({row['condition']}) - {row['missing_category']}:")
        print(f"  phase1_true_length: {row['phase1_true_length']}")
        print(f"  phase2_true_length: {row['phase2_true_length']}")
        print(f"  alignment_score: {row['alignment_score']}")
        if row['phase1_true_sequence']:
            print(f"  Secret (first 50 chars): {row['phase1_true_sequence'][:50]}")
        else:
            print(f"  Secret: EMPTY")
        if row['phase2_true_sequence']:
            print(f"  Guess (first 50 chars): {row['phase2_true_sequence'][:50]}")
        else:
            print(f"  Guess: EMPTY")

    print("\n" + "=" * 80)
    print(f"MISSING SEQUENCES ANALYSIS COMPLETE")
    print(f"Review detailed data in: {output_path}")
    print("=" * 80)

    return problematic


if __name__ == "__main__":
    identify_missing_sequences()
