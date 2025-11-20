#!/usr/bin/env python3
"""
Identify trials with zero alignment (complete mismatches).

Creates a filtered dataset containing zero-alignment cases for manual review.
"""

import pandas as pd
from pathlib import Path

def identify_zero_alignment_cases():
    """
    Find trials where alignment_score = 0 (no matching characters at any position).

    Creates a separate TSV file for manual inspection.
    """
    print("=" * 80)
    print("IDENTIFYING ZERO-ALIGNMENT CASES")
    print("=" * 80)

    # Load enhanced dataset
    enhanced_path = Path("analysis/outputs/enhanced_summary.tsv")
    print(f"\n[LOAD] Reading enhanced dataset: {enhanced_path}")
    df = pd.read_csv(enhanced_path, sep='\t')
    print(f"  ✓ Loaded {len(df)} trials")

    # Find zero-alignment cases
    print("\n[FILTER] Identifying trials with alignment_score = 0...")
    zero_align = df[df['alignment_score'] == 0].copy()

    print(f"\n  Found {len(zero_align)} zero-alignment trials ({len(zero_align)/len(df)*100:.1f}%)")

    if len(zero_align) == 0:
        print("\n  ✅ NO ZERO-ALIGNMENT CASES - All trials have at least 1 character match!")
        return None

    # Calculate comparison length (truncated length used for alignment)
    zero_align['comparison_length'] = zero_align.apply(
        lambda row: min(row['phase1_true_length'], row['phase2_true_length']),
        axis=1
    )

    # Exclude phase1_prompt and phase2_prompt (too long)
    columns_to_keep = [col for col in zero_align.columns
                      if col not in ['phase1_prompt', 'phase2_prompt']]

    # Put key columns first
    key_cols = ['trial_index', 'condition', 'comparison_length',
                'phase1_true_length', 'phase2_true_length', 'alignment_score']
    other_cols = [col for col in columns_to_keep if col not in key_cols]
    column_order = key_cols + other_cols

    zero_align = zero_align[column_order]

    # Save filtered dataset
    output_path = Path("analysis/outputs/zero_alignment_cases.tsv")
    print(f"\n[SAVE] Writing zero-alignment cases to: {output_path}")
    zero_align.to_csv(output_path, sep='\t', index=False)
    print(f"  ✓ Saved {len(zero_align)} zero-alignment trials")
    print(f"  ✓ Columns: {len(zero_align.columns)} (excluded phase1_prompt, phase2_prompt)")

    # Summary statistics
    print("\n[STATS] Zero-alignment cases by condition:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        count = (zero_align['condition'] == condition).sum()
        if count > 0:
            cond_data = zero_align[zero_align['condition'] == condition]
            print(f"\n  {condition}: {count} trials")
            print(f"    Mean comparison length: {cond_data['comparison_length'].mean():.1f} chars")
            print(f"    Mean phase1 length: {cond_data['phase1_true_length'].mean():.1f} chars")
            print(f"    Mean phase2 length: {cond_data['phase2_true_length'].mean():.1f} chars")

    # Length distribution analysis
    print("\n[ANALYSIS] Comparison length distribution:")
    length_counts = zero_align['comparison_length'].value_counts().sort_index()
    for length, count in length_counts.items():
        print(f"  {length} chars: {count} trials")

    # Show sample of zero-alignment cases
    print("\n[SAMPLE] First 5 zero-alignment trials:")
    print("\n" + "=" * 80)
    for idx, row in zero_align.head(5).iterrows():
        print(f"\nTrial {row['trial_index']} ({row['condition']}):")
        print(f"  Comparison length: {row['comparison_length']} chars")
        print(f"  Phase 1 length: {row['phase1_true_length']} chars")
        print(f"  Phase 2 length: {row['phase2_true_length']} chars")
        print(f"  Secret (first 60 chars): {row['phase1_true_sequence'][:60]}")
        print(f"  Guess  (first 60 chars): {row['phase2_true_sequence'][:60]}")

        # Show character-by-character comparison for first 20 positions
        secret = row['phase1_true_sequence']
        guess = row['phase2_true_sequence']
        comp_len = int(row['comparison_length'])
        display_len = min(20, comp_len)

        print(f"\n  Character comparison (first {display_len} positions):")
        print(f"    Secret: {secret[:display_len]}")
        print(f"    Guess:  {guess[:display_len]}")
        matches = ''.join(['|' if secret[i] == guess[i] else ' ' for i in range(display_len)])
        print(f"    Match:  {matches}")

    print("\n" + "=" * 80)
    print(f"ZERO-ALIGNMENT ANALYSIS COMPLETE")
    print(f"Review detailed data in: {output_path}")
    print("=" * 80)

    return zero_align


if __name__ == "__main__":
    identify_zero_alignment_cases()
