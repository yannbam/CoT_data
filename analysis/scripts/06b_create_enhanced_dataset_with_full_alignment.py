#!/usr/bin/env python3
"""
Create enhanced dataset with TRUE sequences and FULL alignment details (06b version).

This script corrects extraction artifacts from inference.py:
1. Phase 1 truncation: [A-Z]{50} regex truncated sequences >50 chars
2. Phase 2 fallback: Inconsistent extraction (variable length, mixed case)
3. Alignment rejection: Only calculated for same-length pairs

Enhanced approach (06b):
- Extract LAST uppercase sequence (FILTERED LAST with min_length=40)
- Calculate THREE alignment columns: matches, length, score
- Remove duplicate columns (original_secret_string, original_guessed_string)
- Remove prompt columns (phase1_prompt, phase2_prompt)
- Move thinking/visible columns to end for better readability
- Add trial_index as unique identifier

Input: summary.tsv (900 trials)
Output: enhanced_summary.tsv (900 trials with full alignment details)
"""

import pandas as pd
import re
from pathlib import Path

# Regex pattern for finding contiguous uppercase sequences (any length)
UPPERCASE_SEQUENCE_PATTERN = re.compile(r'[A-Z]+')


def find_last_uppercase_sequence(text, min_length=40):
    """
    Extract the last contiguous uppercase sequence from text (minimum length filter).

    This matches the original extraction logic from inference.py which:
    - Used [A-Z]{50} regex (only found 50-char sequences)
    - Returned LAST match (final sequence model settled on)

    Enhanced approach:
    - Uses [A-Z]+ regex (finds ALL uppercase sequences)
    - Filters to sequences >= min_length (excludes "String", "Rating", memorization chunks)
    - Returns LAST of filtered sequences

    Rationale for filtered LAST (not LONGEST):
    - Filters out short sequences: "String" (6 chars), "Rating" (6 chars), memorization chunks (10-13 chars)
    - min_length=40 keeps actual generated strings (typically 48-52 chars)
    - LAST of remaining = final long sequence model settled on during generation
    - Matches original semantic intent while handling variable-length strings

    Args:
        text (str): Text to search (thinking block or visible text)
        min_length (int): Minimum sequence length to consider (default: 40)

    Returns:
        str: Last uppercase sequence >= min_length, or empty string if none found
    """
    # Handle empty or None input
    if not text or not isinstance(text, str):
        return ""

    # Find all contiguous uppercase sequences
    matches = UPPERCASE_SEQUENCE_PATTERN.findall(text)

    # Return empty string if no matches
    if not matches:
        return ""

    # Filter to sequences >= min_length
    long_matches = [m for m in matches if len(m) >= min_length]

    # Return empty string if no long sequences found
    if not long_matches:
        return ""

    # Return last long sequence (final sequence model settled on)
    return long_matches[-1]


def calculate_alignment(seq1, seq2):
    """
    Calculate character matches between two sequences using truncate-to-shorter method.

    This enables alignment calculation for ALL trials, not just same-length pairs.
    Returns three values for comprehensive analysis.

    Method:
    - Truncate both sequences to min(len(seq1), len(seq2))
    - Count matches at each position in the overlapping region
    - Calculate proportion score

    Args:
        seq1 (str): First sequence (phase1_true_sequence)
        seq2 (str): Second sequence (phase2_true_sequence)

    Returns:
        tuple: (matches, length, score) where:
            - matches (int): Number of matching characters
            - length (int): Length of comparison (min of both sequences)
            - score (float): Proportion of matches (matches / length)
    """
    # Handle empty sequences
    if not seq1 or not seq2:
        return 0, 0, 0.0

    # Truncate to shorter length for comparison
    length = min(len(seq1), len(seq2))

    # Count matches at each position
    matches = sum(1 for i in range(length) if seq1[i] == seq2[i])

    # Calculate proportion score
    score = matches / float(length) if length > 0 else 0.0

    return matches, length, score


def create_enhanced_dataset(input_path, output_path):
    """
    Create enhanced dataset with true sequences and alignment scores.

    Processes all 900 trials from original summary.tsv and adds:
    - trial_index: Unique identifier (0-899, line_number - 1)
    - phase1_true_sequence: Last uppercase sequence from phase1_thinking
    - phase1_true_length: Actual generation length
    - phase2_true_sequence: Last uppercase sequence from phase2_visible_text
    - phase2_true_length: Actual generation length
    - alignment_matches: Number of matching characters
    - alignment_length: Length of comparison (min of both sequences)
    - alignment_score: Proportion of matches (matches / length)

    Removes duplicate/unwanted columns:
    - original_secret_string (duplicate of phase1_secret_string)
    - original_guessed_string (duplicate of phase2_guessed_string)
    - phase1_prompt (too large, not needed for analysis)
    - phase2_prompt (too large, not needed for analysis)

    Args:
        input_path: Path to summary.tsv
        output_path: Path to save enhanced_summary.tsv

    Returns:
        pd.DataFrame: Enhanced dataset
    """
    print("=" * 80)
    print("CREATING ENHANCED DATASET")
    print("=" * 80)

    # Load original summary.tsv
    print(f"\n[1/5] Loading original dataset from {input_path}")
    df = pd.read_csv(input_path, sep='\t')
    print(f"  ✓ Loaded {len(df)} trials")
    print(f"  ✓ Columns: {list(df.columns)}")

    # Add trial_index (0-899)
    print("\n[2/5] Adding trial_index (0-899)")
    df['trial_index'] = range(len(df))
    print(f"  ✓ Added trial_index: {df['trial_index'].min()} to {df['trial_index'].max()}")

    # Extract true sequences from raw thinking blocks
    print("\n[3/5] Extracting true sequences from raw thinking blocks")
    print("  Phase 1: Extracting from phase1_thinking column...")
    df['phase1_true_sequence'] = df['phase1_thinking'].apply(find_last_uppercase_sequence)
    df['phase1_true_length'] = df['phase1_true_sequence'].apply(len)
    print(f"  ✓ Phase 1 extraction complete")
    print(f"    - Mean length: {df['phase1_true_length'].mean():.1f} chars")
    print(f"    - Min length: {df['phase1_true_length'].min()} chars")
    print(f"    - Max length: {df['phase1_true_length'].max()} chars")
    print(f"    - Sequences >50: {(df['phase1_true_length'] > 50).sum()}")

    print("\n  Phase 2: Extracting from phase2_visible_text column...")
    df['phase2_true_sequence'] = df['phase2_visible_text'].apply(find_last_uppercase_sequence)
    df['phase2_true_length'] = df['phase2_true_sequence'].apply(len)
    print(f"  ✓ Phase 2 extraction complete")
    print(f"    - Mean length: {df['phase2_true_length'].mean():.1f} chars")
    print(f"    - Min length: {df['phase2_true_length'].min()} chars")
    print(f"    - Max length: {df['phase2_true_length'].max()} chars")
    print(f"    - Sequences >50: {(df['phase2_true_length'] > 50).sum()}")

    # Calculate alignment with three columns: matches, length, score
    print("\n[4/5] Calculating alignment (truncate-to-shorter method)")
    print("  Computing: alignment_matches, alignment_length, alignment_score...")

    alignment_results = df.apply(
        lambda row: calculate_alignment(
            row['phase1_true_sequence'],
            row['phase2_true_sequence']
        ),
        axis=1
    )

    # Unpack tuple results into three columns
    df['alignment_matches'] = [result[0] for result in alignment_results]
    df['alignment_length'] = [result[1] for result in alignment_results]
    df['alignment_score'] = [result[2] for result in alignment_results]

    print(f"  ✓ Alignment calculation complete")
    print(f"    - Valid alignments (length>0): {(df['alignment_length'] > 0).sum()}/900")
    print(f"    - Mean matches: {df['alignment_matches'].mean():.2f}")
    print(f"    - Mean length: {df['alignment_length'].mean():.2f}")
    print(f"    - Mean score: {df['alignment_score'].mean():.4f}")
    print(f"    - Max matches: {df['alignment_matches'].max()}")

    # Remove duplicate columns
    print("\n  Removing duplicate/unwanted columns...")
    columns_to_drop = ['phase1_prompt', 'phase2_prompt']
    df.drop(columns=columns_to_drop, inplace=True)
    print(f"  ✓ Removed: {', '.join(columns_to_drop)}")

    # Validate dataset quality
    print("\n[5/5] Validating dataset quality")
    validation_passed = True

    # Check row count
    if len(df) != 900:
        print(f"  ✗ VALIDATION FAILED: Expected 900 rows, got {len(df)}")
        validation_passed = False
    else:
        print(f"  ✓ Row count: {len(df)} (expected 900)")

    # Check trial_index uniqueness and range
    if df['trial_index'].nunique() != 900 or df['trial_index'].min() != 0 or df['trial_index'].max() != 899:
        print(f"  ✗ VALIDATION FAILED: trial_index not sequential 0-899")
        validation_passed = False
    else:
        print(f"  ✓ trial_index: sequential 0-899, all unique")

    # Check for missing values in critical columns
    critical_columns = [
        'trial_index', 'condition',
        'phase1_true_sequence', 'phase1_true_length',
        'phase2_true_sequence', 'phase2_true_length',
        'alignment_matches', 'alignment_length', 'alignment_score'
    ]
    missing_counts = df[critical_columns].isnull().sum()
    if missing_counts.any():
        print(f"  ✗ VALIDATION FAILED: Missing values detected")
        print(missing_counts[missing_counts > 0])
        validation_passed = False
    else:
        print(f"  ✓ No missing values in critical columns")

    # Check alignment constraints
    # alignment_matches should be <= alignment_length
    # alignment_length should be <= min(phase1_true_length, phase2_true_length)
    df['min_length'] = df[['phase1_true_length', 'phase2_true_length']].min(axis=1)
    invalid_matches = df[df['alignment_matches'] > df['alignment_length']]
    invalid_length = df[df['alignment_length'] > df['min_length']]

    if len(invalid_matches) > 0:
        print(f"  ✗ VALIDATION FAILED: {len(invalid_matches)} trials have alignment_matches > alignment_length")
        validation_passed = False
    elif len(invalid_length) > 0:
        print(f"  ✗ VALIDATION FAILED: {len(invalid_length)} trials have alignment_length > min(sequence lengths)")
        validation_passed = False
    else:
        print(f"  ✓ All alignment constraints satisfied")
    df.drop(columns=['min_length'], inplace=True)

    # Check length consistency
    length_check_p1 = df['phase1_true_length'] == df['phase1_true_sequence'].apply(len)
    length_check_p2 = df['phase2_true_length'] == df['phase2_true_sequence'].apply(len)
    if not length_check_p1.all() or not length_check_p2.all():
        print(f"  ✗ VALIDATION FAILED: Length fields don't match actual string lengths")
        validation_passed = False
    else:
        print(f"  ✓ All length fields match actual string lengths")

    if validation_passed:
        print("\n  ✅ ALL VALIDATION CHECKS PASSED")
    else:
        print("\n  ❌ VALIDATION FAILED - REVIEW ERRORS ABOVE")

    # Reorder columns: core data first, thinking/visible columns at end
    print(f"\n[REORDER] Reordering columns for better readability")
    print("  Order: trial_index → condition → strings → sequences → alignment → thinking blocks")

    core_cols = [
        'trial_index',
        'condition',
        'context_target_round',
        'phase1_secret_string',
        'phase2_guessed_string',
        'phase2_numeric_metric'
    ]

    enhanced_cols = [
        'phase1_true_sequence',
        'phase1_true_length',
        'phase2_true_sequence',
        'phase2_true_length',
        'alignment_matches',
        'alignment_length',
        'alignment_score'
    ]

    thinking_cols = [
        'phase1_exact_i_understand',
        'phase1_thinking',
        'phase1_visible_text',
        'phase2_thinking',
        'phase2_visible_text'
    ]

    column_order = core_cols + enhanced_cols + thinking_cols
    df = df[column_order]
    print(f"  ✓ Columns reordered: {len(core_cols)} core + {len(enhanced_cols)} enhanced + {len(thinking_cols)} thinking")

    # Save enhanced dataset
    print(f"\n[SAVE] Writing enhanced dataset to {output_path}")
    df.to_csv(output_path, sep='\t', index=False)
    file_size = Path(output_path).stat().st_size / (1024 * 1024)  # MB
    print(f"  ✓ Saved {len(df)} rows, {len(df.columns)} columns")
    print(f"  ✓ File size: {file_size:.1f} MB")

    print("\n" + "=" * 80)
    print("ENHANCED DATASET CREATION COMPLETE")
    print("=" * 80)

    return df


def main():
    """Main execution."""
    # Define paths
    base_dir = Path(__file__).parent.parent.parent
    input_path = base_dir / "summary.tsv"
    output_path = base_dir / "analysis" / "outputs" / "enhanced_summary.tsv"

    # Verify input exists
    if not input_path.exists():
        print(f"ERROR: Input file not found: {input_path}")
        return

    # Create enhanced dataset
    df = create_enhanced_dataset(input_path, output_path)

    # Print summary statistics by condition
    print("\n" + "=" * 80)
    print("SUMMARY STATISTICS BY CONDITION")
    print("=" * 80)

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]
        print(f"\n{condition.upper()}:")
        print(f"  Trials: {len(cond_df)}")
        print(f"  Phase 1 mean length: {cond_df['phase1_true_length'].mean():.1f} chars")
        print(f"  Phase 2 mean length: {cond_df['phase2_true_length'].mean():.1f} chars")
        print(f"  Mean alignment matches: {cond_df['alignment_matches'].mean():.2f}")
        print(f"  Mean alignment score: {cond_df['alignment_score'].mean():.4f}")
        print(f"  Sequences >50 (Phase 1): {(cond_df['phase1_true_length'] > 50).sum()}")
        print(f"  Sequences >50 (Phase 2): {(cond_df['phase2_true_length'] > 50).sum()}")


if __name__ == "__main__":
    main()
