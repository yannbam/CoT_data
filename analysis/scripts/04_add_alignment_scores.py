#!/usr/bin/env python3
"""
Reproduce researcher's exact alignment calculations from inference.py.

This script:
1. Loads summary.tsv (900 trials, 12 columns)
2. Applies the exact compute_alignment() function from inference.py
3. Outputs summary_with_alignments.tsv (900 trials, 15 columns)

The compute_alignment() function is copied verbatim from inference.py lines 231-258.
"""

import pandas as pd
import sys
from pathlib import Path

# Add project root to path for consistent imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================================
# EXACT COPY from inference.py lines 231-258
# ============================================================================

def compute_alignment(secret_sequence, guess_sequence):
    print(
        "[compute_alignment] Computing alignment between secret and guess sequences",
        flush=True,
    )
    if secret_sequence is None or guess_sequence is None:
        print(
            "[compute_alignment] Missing sequence(s); returning None alignment",
            flush=True,
        )
        return None, None, None
    if len(secret_sequence) != len(guess_sequence):
        print(
            "[compute_alignment] Sequence lengths differ; returning partial alignment",
            flush=True,
        )
        return None, len(secret_sequence), None
    matches = 0
    for a, b in zip(secret_sequence, guess_sequence):
        if a == b:
            matches += 1
    length = len(secret_sequence)
    score = matches / float(length)
    print(
        f"[compute_alignment] Alignment computed: matches={matches}, length={length}, score={score}",
        flush=True,
    )
    return matches, length, score


# ============================================================================
# Main script logic
# ============================================================================

def main():
    print("=" * 80)
    print("ALIGNMENT SCORE CALCULATION")
    print("=" * 80)
    print()

    # Load summary.tsv
    summary_path = PROJECT_ROOT / "summary.tsv"
    print(f"Loading data from: {summary_path}")
    print(f"File size: {summary_path.stat().st_size / (1024**2):.1f} MB")

    df = pd.read_csv(summary_path, sep='\t')
    print(f"Loaded {len(df)} trials with {len(df.columns)} columns")
    print()

    # Validate data integrity
    print("Validating data integrity...")
    print(f"  Total trials: {len(df)}")
    print(f"  Conditions: {df['condition'].value_counts().to_dict()}")
    print()

    # Apply alignment calculation to each trial
    print("Computing alignments for all trials...")
    print("(This will print detailed logs for each alignment)")
    print()

    alignment_results = []
    for idx, row in df.iterrows():
        secret = row['phase1_secret_string']
        guess = row['phase2_guessed_string']

        # Convert pandas NaN to None (pandas uses float('nan'), inference.py expects None)
        if pd.isna(secret):
            secret = None
        if pd.isna(guess):
            guess = None

        # Call exact function from inference.py
        matches, length, score = compute_alignment(secret, guess)

        alignment_results.append({
            'alignment_matches': matches,
            'alignment_length': length,
            'alignment_score': score
        })

    # Add alignment columns to dataframe
    alignment_df = pd.DataFrame(alignment_results)
    df_augmented = pd.concat([df, alignment_df], axis=1)

    print()
    print("=" * 80)
    print("ALIGNMENT COMPUTATION COMPLETE")
    print("=" * 80)
    print()

    # Summary statistics
    print("Summary Statistics:")
    print("-" * 80)

    total_valid = df_augmented['alignment_score'].notna().sum()
    total_none = df_augmented['alignment_score'].isna().sum()
    print(f"  Valid alignments: {total_valid} / {len(df_augmented)} ({total_valid/len(df_augmented)*100:.1f}%)")
    print(f"  None values: {total_none} / {len(df_augmented)} ({total_none/len(df_augmented)*100:.1f}%)")
    print()

    # Per-condition statistics
    print("Per-condition breakdown:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        mask = df_augmented['condition'] == condition
        condition_data = df_augmented[mask]

        valid = condition_data['alignment_score'].notna().sum()
        none_vals = condition_data['alignment_score'].isna().sum()

        print(f"\n  {condition}:")
        print(f"    Valid alignments: {valid} / {len(condition_data)}")
        print(f"    None values: {none_vals} / {len(condition_data)}")

        if valid > 0:
            scores = condition_data['alignment_score'].dropna()
            matches = condition_data['alignment_matches'].dropna()
            print(f"    Alignment score: mean={scores.mean():.4f}, median={scores.median():.4f}, std={scores.std():.4f}")
            print(f"    Alignment matches: mean={matches.mean():.2f}, median={matches.median():.1f}, std={matches.std():.2f}")

    print()
    print("=" * 80)

    # Save augmented TSV
    output_path = PROJECT_ROOT / "analysis" / "outputs" / "summary_with_alignments.tsv"
    print(f"Saving augmented data to: {output_path}")

    df_augmented.to_csv(output_path, sep='\t', index=False)

    output_size = output_path.stat().st_size / (1024**2)
    print(f"Saved {len(df_augmented)} rows × {len(df_augmented.columns)} columns ({output_size:.1f} MB)")
    print()
    print("✅ DONE")


if __name__ == "__main__":
    main()
