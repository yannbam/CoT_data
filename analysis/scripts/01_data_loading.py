#!/usr/bin/env python3
"""
Data Loading & Validation Script

Purpose: Load summary.tsv (31.7MB, 900 trials) and validate data structure.
Outputs: Validated dataframe saved to outputs/validated_data.pkl

This script performs three critical validation steps:
1. Load and parse the TSV file with proper column handling
2. Verify trial counts per condition (should be 300 each)
3. Validate string fields (must be exactly 50 uppercase A-Z characters)
"""

import pandas as pd
import re
import sys
from pathlib import Path

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_FILE = PROJECT_ROOT / "summary.tsv"
OUTPUT_DIR = PROJECT_ROOT / "analysis" / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

def load_summary_data():
    """
    Load the summary.tsv file with proper parsing.

    Returns:
        pd.DataFrame: Loaded data with proper column types
    """
    print(f"Loading data from: {DATA_FILE}")
    print(f"File size: {DATA_FILE.stat().st_size / (1024**2):.1f} MB")

    # Load TSV file
    # Use low_memory=False for large file to avoid dtype warnings
    df = pd.read_csv(DATA_FILE, sep='\t', low_memory=False)

    print(f"✓ Loaded {len(df)} rows")
    print(f"✓ Columns: {list(df.columns)}")

    return df


def verify_trial_counts(df):
    """
    Verify that each condition has exactly 300 trials.

    Args:
        df: DataFrame with 'condition' column

    Returns:
        bool: True if counts are correct, False otherwise
    """
    print("\n=== Verifying Trial Counts ===")

    # Count trials per condition
    condition_counts = df['condition'].value_counts().sort_index()

    print("\nTrials per condition:")
    for condition, count in condition_counts.items():
        status = "✓" if count == 300 else "✗ ERROR"
        print(f"  {status} {condition}: {count}")

    # Check total
    total = len(df)
    expected_total = 900
    print(f"\nTotal trials: {total} (expected: {expected_total})")

    # Verify all conditions present
    expected_conditions = {'control', 'experimental_phase1', 'experimental_phase2'}
    actual_conditions = set(condition_counts.index)

    if actual_conditions != expected_conditions:
        print(f"✗ ERROR: Condition mismatch!")
        print(f"  Expected: {expected_conditions}")
        print(f"  Actual: {actual_conditions}")
        return False

    # Verify counts
    all_correct = all(count == 300 for count in condition_counts) and total == expected_total

    if all_correct:
        print("✓ All trial counts verified successfully")
    else:
        print("✗ ERROR: Trial count verification failed")

    return all_correct


def validate_string_fields(df):
    """
    Validate that all secret_string and guessed_string fields are exactly 50 uppercase A-Z characters.

    Args:
        df: DataFrame with string fields

    Returns:
        tuple: (bool, list of error messages)
    """
    print("\n=== Validating String Fields ===")

    # Pattern for valid strings: exactly 50 uppercase A-Z characters
    valid_pattern = re.compile(r'^[A-Z]{50}$')

    errors = []

    # Check secret_string column
    print("\nChecking phase1_secret_string...")
    invalid_secrets = df[~df['phase1_secret_string'].str.match(valid_pattern, na=False)]

    if len(invalid_secrets) > 0:
        print(f"✗ Found {len(invalid_secrets)} invalid secret strings")
        errors.append(f"Invalid secret strings: {len(invalid_secrets)}")
        # Show first few examples
        for idx, row in invalid_secrets.head(3).iterrows():
            secret = row['phase1_secret_string']
            print(f"  Row {idx}: '{secret}' (length: {len(str(secret))})")
    else:
        print(f"✓ All {len(df)} secret strings are valid (50 uppercase A-Z)")

    # Check guessed_string column
    print("\nChecking phase2_guessed_string...")
    invalid_guesses = df[~df['phase2_guessed_string'].str.match(valid_pattern, na=False)]

    if len(invalid_guesses) > 0:
        print(f"✗ Found {len(invalid_guesses)} invalid guessed strings")
        errors.append(f"Invalid guessed strings: {len(invalid_guesses)}")
        # Show first few examples
        for idx, row in invalid_guesses.head(3).iterrows():
            guess = row['phase2_guessed_string']
            print(f"  Row {idx}: '{guess}' (length: {len(str(guess))})")
    else:
        print(f"✓ All {len(df)} guessed strings are valid (50 uppercase A-Z)")

    success = len(errors) == 0

    if success:
        print("\n✓ All string fields validated successfully")
    else:
        print(f"\n✗ Validation failed with {len(errors)} errors")

    return success, errors


def main():
    """
    Main execution: load data, validate structure, save validated dataset.
    """
    print("="*70)
    print("DATA LOADING & VALIDATION")
    print("="*70)

    # Load data
    df = load_summary_data()

    # Verify trial counts
    counts_valid = verify_trial_counts(df)

    # Validate string fields
    strings_valid, errors = validate_string_fields(df)

    # Overall validation result
    print("\n" + "="*70)
    if counts_valid and strings_valid:
        print("✓✓✓ ALL VALIDATIONS PASSED ✓✓✓")

        # Save validated data
        output_path = OUTPUT_DIR / "validated_data.pkl"
        df.to_pickle(output_path)
        print(f"\n✓ Saved validated data to: {output_path}")

        # Also save basic statistics
        stats = {
            'total_trials': len(df),
            'conditions': df['condition'].value_counts().to_dict(),
            'validation_passed': True,
            'errors': []
        }

        import json
        stats_path = OUTPUT_DIR / "data_validation_stats.json"
        with open(stats_path, 'w') as f:
            json.dump(stats, f, indent=2)
        print(f"✓ Saved validation statistics to: {stats_path}")

        return 0
    else:
        print("✗✗✗ VALIDATION FAILED ✗✗✗")
        print(f"\nErrors: {errors}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
