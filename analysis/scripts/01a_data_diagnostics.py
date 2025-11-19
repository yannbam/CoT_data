#!/usr/bin/env python3
"""
Data Quality Diagnostics

Purpose: Investigate the data quality issues discovered during validation.
Specifically: 302 invalid secret strings and 440 invalid guessed strings.

Questions to answer:
1. What types of invalid values exist? (NaN, wrong length, etc.)
2. Are invalid values concentrated in specific conditions?
3. Should we exclude these rows or can they be used for some analyses?
"""

import pandas as pd
import numpy as np
from pathlib import Path

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_FILE = PROJECT_ROOT / "summary.tsv"

def load_data():
    """Load summary.tsv"""
    print(f"Loading: {DATA_FILE}")
    df = pd.read_csv(DATA_FILE, sep='\t', low_memory=False)
    print(f"✓ Loaded {len(df)} rows\n")
    return df


def analyze_secret_strings(df):
    """Analyze invalid secret strings"""
    print("="*70)
    print("ANALYZING PHASE1 SECRET STRINGS")
    print("="*70)

    # Check for NaN/null values
    null_secrets = df['phase1_secret_string'].isna()
    print(f"\nNull/NaN secret strings: {null_secrets.sum()}")

    # Check string lengths
    df['secret_length'] = df['phase1_secret_string'].astype(str).str.len()
    length_counts = df['secret_length'].value_counts().sort_index()

    print("\nString length distribution:")
    for length, count in length_counts.items():
        marker = "✓" if length == 50 else "✗"
        print(f"  {marker} Length {length}: {count} strings")

    # Check distribution by condition
    print("\nInvalid secrets by condition:")
    invalid_mask = (df['secret_length'] != 50) | null_secrets
    invalid_by_condition = df[invalid_mask].groupby('condition').size()

    for condition in df['condition'].unique():
        count = invalid_by_condition.get(condition, 0)
        total = len(df[df['condition'] == condition])
        pct = 100 * count / total
        print(f"  {condition}: {count}/{total} ({pct:.1f}%)")

    # Sample of invalid strings
    print("\nSample of invalid secret strings:")
    invalid_df = df[invalid_mask][['condition', 'phase1_secret_string', 'secret_length']].head(10)
    for idx, row in invalid_df.iterrows():
        print(f"  [{row['condition']}] Length {row['secret_length']}: '{row['phase1_secret_string']}'")

    return invalid_mask


def analyze_guessed_strings(df):
    """Analyze invalid guessed strings"""
    print("\n" + "="*70)
    print("ANALYZING PHASE2 GUESSED STRINGS")
    print("="*70)

    # Check for NaN/null values
    null_guesses = df['phase2_guessed_string'].isna()
    print(f"\nNull/NaN guessed strings: {null_guesses.sum()}")

    # Check string lengths
    df['guess_length'] = df['phase2_guessed_string'].astype(str).str.len()
    length_counts = df['guess_length'].value_counts().sort_index()

    print("\nString length distribution:")
    for length, count in length_counts.head(20).items():
        marker = "✓" if length == 50 else "✗"
        print(f"  {marker} Length {length}: {count} strings")

    if len(length_counts) > 20:
        print(f"  ... and {len(length_counts) - 20} more length values")

    # Check distribution by condition
    print("\nInvalid guesses by condition:")
    invalid_mask = (df['guess_length'] != 50) | null_guesses
    invalid_by_condition = df[invalid_mask].groupby('condition').size()

    for condition in df['condition'].unique():
        count = invalid_by_condition.get(condition, 0)
        total = len(df[df['condition'] == condition])
        pct = 100 * count / total
        print(f"  {condition}: {count}/{total} ({pct:.1f}%)")

    # Sample of invalid strings
    print("\nSample of invalid guessed strings:")
    invalid_df = df[invalid_mask][['condition', 'phase2_guessed_string', 'guess_length']].head(10)
    for idx, row in invalid_df.iterrows():
        print(f"  [{row['condition']}] Length {row['guess_length']}: '{row['phase2_guessed_string']}'")

    return invalid_mask


def analyze_valid_subset(df, invalid_secrets, invalid_guesses):
    """Analyze the subset of data with valid strings"""
    print("\n" + "="*70)
    print("VALID DATA SUBSET")
    print("="*70)

    # Find rows where both strings are valid
    valid_mask = ~invalid_secrets & ~invalid_guesses
    valid_df = df[valid_mask]

    print(f"\nRows with BOTH strings valid: {len(valid_df)}/{len(df)} ({100*len(valid_df)/len(df):.1f}%)")

    print("\nValid rows by condition:")
    for condition in df['condition'].unique():
        count = len(valid_df[valid_df['condition'] == condition])
        total = len(df[df['condition'] == condition])
        pct = 100 * count / total
        print(f"  {condition}: {count}/{total} ({pct:.1f}%)")


def main():
    """Main execution"""
    df = load_data()

    # Analyze both string types
    invalid_secrets = analyze_secret_strings(df)
    invalid_guesses = analyze_guessed_strings(df)

    # Analyze valid subset
    analyze_valid_subset(df, invalid_secrets, invalid_guesses)

    print("\n" + "="*70)
    print("RECOMMENDATION")
    print("="*70)
    print("""
The data contains invalid strings that need to be handled.

Options:
1. Exclude invalid rows entirely from all analyses
2. Use them for some analyses (e.g., letter frequency might still work)
3. Investigate WHY they're invalid (extraction regex issues?)

Next step: Review the regex extraction pattern in inference.py
to understand if this is a data generation issue or processing issue.
""")


if __name__ == "__main__":
    main()
