#!/usr/bin/env python3
"""
BUG-FIXED VERSION: Corrected alignment calculations with proper length handling.

This script:
1. Loads summary.tsv (900 trials, 12 columns)
2. Applies the CORRECTED compute_alignment() function
3. Outputs summary_with_alignments_bugfix.tsv (900 trials, 15 columns)

BUG FIX: The original compute_alignment() from inference.py had a critical bug
where it returned (None, len(secret), None) when sequence lengths differed,
without computing any actual alignment. This fix:
- Removes early exit on length mismatch
- Uses zip() to compare characters (automatically handles different lengths)
- Sets length to min(len(secret), len(guess)) - the actual compared length
- Correctly computes matches, length, and score for all cases
"""

import pandas as pd
import sys
from pathlib import Path

# Add project root to path for consistent imports
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


# ============================================================================
# ORIGINAL BUGGY VERSION (commented out for reference)
# ============================================================================
# def compute_alignment(secret_sequence, guess_sequence):
#     print(
#         "[compute_alignment] Computing alignment between secret and guess sequences",
#         flush=True,
#     )
#     if secret_sequence is None or guess_sequence is None:
#         print(
#             "[compute_alignment] Missing sequence(s); returning None alignment",
#             flush=True,
#         )
#         return None, None, None
#     if len(secret_sequence) != len(guess_sequence):  # ⚠️ BUG: Early exit!
#         print(
#             "[compute_alignment] Sequence lengths differ; returning partial alignment",
#             flush=True,
#         )
#         return None, len(secret_sequence), None  # ⚠️ BUG: Returns None without computing!
#     matches = 0
#     for a, b in zip(secret_sequence, guess_sequence):
#         if a == b:
#             matches += 1
#     length = len(secret_sequence)
#     score = matches / float(length)
#     print(
#         f"[compute_alignment] Alignment computed: matches={matches}, length={length}, score={score}",
#         flush=True,
#     )
#     return matches, length, score


# ============================================================================
# CORRECTED VERSION - Handles different-length sequences properly
# ============================================================================

def compute_alignment(secret_sequence, guess_sequence):
    """
    Compute character-by-character alignment between two sequences.

    Fixed version that properly handles sequences of different lengths:
    - Uses zip() which automatically truncates to shorter sequence
    - Returns actual match count for overlapping portion
    - Sets length to the shorter length (what was actually compared)

    Args:
        secret_sequence: Original generated string (or None)
        guess_sequence: Recalled/guessed string (or None)

    Returns:
        (matches, length, score) tuple where:
        - matches: Number of positions where characters match
        - length: Length of comparison (min of both sequences)
        - score: matches / length (proportion of matches)

        Returns (None, None, None) if either sequence is None.
    """
    print(
        "[compute_alignment] Computing alignment between secret and guess sequences",
        flush=True,
    )

    # Handle None sequences
    if secret_sequence is None or guess_sequence is None:
        print(
            "[compute_alignment] Missing sequence(s); returning None alignment",
            flush=True,
        )
        return None, None, None

    # Count matches using zip (automatically handles different lengths)
    # zip stops at the shorter sequence, which is the correct behavior
    matches = sum(1 for a, b in zip(secret_sequence, guess_sequence) if a == b)

    # Length is the shorter of the two sequences (what zip actually compared)
    length = min(len(secret_sequence), len(guess_sequence))

    # Calculate score (handle edge case of empty sequences)
    score = matches / float(length) if length > 0 else 0.0

    # Log length difference if sequences differ
    if len(secret_sequence) != len(guess_sequence):
        print(
            f"[compute_alignment] Length mismatch: secret={len(secret_sequence)}, "
            f"guess={len(guess_sequence)}, comparing first {length} chars",
            flush=True,
        )

    print(
        f"[compute_alignment] Alignment computed: matches={matches}, length={length}, score={score:.4f}",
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

    # Save augmented TSV with bugfix suffix
    output_path = PROJECT_ROOT / "analysis" / "outputs" / "summary_with_alignments_bugfix.tsv"
    print(f"Saving augmented data to: {output_path}")

    df_augmented.to_csv(output_path, sep='\t', index=False)

    output_size = output_path.stat().st_size / (1024**2)
    print(f"Saved {len(df_augmented)} rows × {len(df_augmented.columns)} columns ({output_size:.1f} MB)")
    print()
    print("✅ DONE")


if __name__ == "__main__":
    main()
