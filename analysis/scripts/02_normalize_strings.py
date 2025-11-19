#!/usr/bin/env python3
"""
String Normalization Script

Purpose: Normalize all strings to exactly 50 characters for analysis.

Strategy:
1. Load raw data from summary.tsv
2. For each string (secret and guessed):
   - If < 50 chars: Right-pad with spaces
   - If > 50 chars: Truncate to 50 chars
   - If = 50 chars: Keep as-is
   - If NaN/None: Keep as NaN (cannot normalize)
3. Calculate alignment scores on normalized strings
4. Save normalized dataset for analysis

This allows us to use more data while maintaining comparable alignment calculations.
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_FILE = PROJECT_ROOT / "summary.tsv"
OUTPUT_DIR = PROJECT_ROOT / "analysis" / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)


def normalize_string_to_50(s):
    """
    Normalize a string to exactly 50 characters.

    Args:
        s: Input string (may be None, NaN, or any length)

    Returns:
        str or None: Normalized 50-character string, or None if input is invalid
    """
    # Handle NaN/None
    if pd.isna(s) or s is None:
        return None

    # Convert to string (in case it's not already)
    s = str(s)

    # Get current length
    length = len(s)

    if length == 50:
        # Already correct length
        return s
    elif length < 50:
        # Right-pad with spaces
        return s + ' ' * (50 - length)
    else:
        # Truncate to 50 characters
        return s[:50]


def compute_alignment_normalized(secret, guess):
    """
    Compute character-by-character alignment between two strings.

    Args:
        secret: Secret string (may be None)
        guess: Guessed string (may be None)

    Returns:
        tuple: (matches, length, score) or (None, None, None) if either string is None
    """
    # Handle None/NaN
    if secret is None or guess is None:
        return None, None, None

    # Both strings should be exactly 50 characters at this point
    if len(secret) != 50 or len(guess) != 50:
        print(f"WARNING: String lengths are not 50! secret={len(secret)}, guess={len(guess)}")
        return None, None, None

    # Count character matches at each position
    matches = sum(1 for a, b in zip(secret, guess) if a == b)
    length = 50
    score = matches / float(length)

    return matches, length, score


def main():
    """Main execution: normalize strings and compute alignment scores"""
    print("="*70)
    print("STRING NORMALIZATION AND ALIGNMENT CALCULATION")
    print("="*70)

    # Load data
    print(f"\nLoading: {DATA_FILE}")
    df = pd.read_csv(DATA_FILE, sep='\t', low_memory=False)
    print(f"✓ Loaded {len(df)} trials")

    # Track original string lengths before normalization
    df['original_secret_length'] = df['phase1_secret_string'].astype(str).str.len()
    df['original_guess_length'] = df['phase2_guessed_string'].astype(str).str.len()

    # Normalize strings
    print("\n=== Normalizing Strings ===")
    print("Normalizing secret strings...")
    df['normalized_secret'] = df['phase1_secret_string'].apply(normalize_string_to_50)

    print("Normalizing guessed strings...")
    df['normalized_guess'] = df['phase2_guessed_string'].apply(normalize_string_to_50)

    # Count successful normalizations
    secret_normalized = df['normalized_secret'].notna().sum()
    guess_normalized = df['normalized_guess'].notna().sum()
    both_valid = (df['normalized_secret'].notna() & df['normalized_guess'].notna()).sum()

    print(f"\n✓ Normalized {secret_normalized}/{len(df)} secret strings")
    print(f"✓ Normalized {guess_normalized}/{len(df)} guessed strings")
    print(f"✓ Both strings valid: {both_valid}/{len(df)} trials")

    # Compute alignment scores on normalized strings
    print("\n=== Computing Alignment Scores ===")
    alignment_results = df.apply(
        lambda row: compute_alignment_normalized(row['normalized_secret'], row['normalized_guess']),
        axis=1
    )

    # Unpack results
    df['alignment_matches'] = [r[0] for r in alignment_results]
    df['alignment_length'] = [r[1] for r in alignment_results]
    df['alignment_score'] = [r[2] for r in alignment_results]

    # Count valid alignment scores
    valid_alignments = df['alignment_score'].notna().sum()
    print(f"✓ Computed {valid_alignments}/{len(df)} alignment scores")

    # Summary statistics by condition
    print("\n=== Alignment Statistics by Condition ===")
    for condition in df['condition'].unique():
        cond_data = df[df['condition'] == condition]
        valid = cond_data['alignment_score'].notna().sum()
        mean_score = cond_data['alignment_score'].mean()
        mean_matches = cond_data['alignment_matches'].mean()

        print(f"\n{condition}:")
        print(f"  Valid alignments: {valid}/{len(cond_data)}")
        print(f"  Mean alignment score: {mean_score:.4f}" if not pd.isna(mean_score) else "  Mean alignment score: N/A")
        print(f"  Mean character matches: {mean_matches:.2f}" if not pd.isna(mean_matches) else "  Mean character matches: N/A")

    # Save normalized dataset
    output_path = OUTPUT_DIR / "normalized_data.pkl"
    df.to_pickle(output_path)
    print(f"\n✓ Saved normalized data to: {output_path}")

    # Also save as CSV for easy inspection
    csv_path = OUTPUT_DIR / "normalized_data.csv"
    # Save subset of columns for readability
    subset_cols = [
        'condition',
        'phase1_secret_string',
        'phase2_guessed_string',
        'normalized_secret',
        'normalized_guess',
        'original_secret_length',
        'original_guess_length',
        'alignment_matches',
        'alignment_score',
        'phase2_numeric_metric'
    ]
    df[subset_cols].to_csv(csv_path, index=False)
    print(f"✓ Saved CSV preview to: {csv_path}")

    # Create summary statistics file
    import json
    stats = {
        'total_trials': len(df),
        'trials_by_condition': df['condition'].value_counts().to_dict(),
        'valid_alignments_total': int(valid_alignments),
        'valid_alignments_by_condition': df[df['alignment_score'].notna()].groupby('condition').size().to_dict(),
        'mean_alignment_score_by_condition': df.groupby('condition')['alignment_score'].mean().to_dict(),
        'mean_matches_by_condition': df.groupby('condition')['alignment_matches'].mean().to_dict(),
    }

    stats_path = OUTPUT_DIR / "normalization_stats.json"
    with open(stats_path, 'w') as f:
        json.dump(stats, f, indent=2)
    print(f"✓ Saved statistics to: {stats_path}")

    print("\n" + "="*70)
    print("✓✓✓ NORMALIZATION COMPLETE ✓✓✓")
    print("="*70)
    print(f"""
Summary:
- Original data: {len(df)} trials
- Valid alignments after normalization: {valid_alignments} ({100*valid_alignments/len(df):.1f}%)
- Increase from strict filtering: {valid_alignments - 318} additional trials ({100*(valid_alignments-318)/318:.1f}% gain)

This normalized dataset can now be used for statistical analysis.
All alignment scores are computed on 50-character strings (padded or truncated as needed).
""")

    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
