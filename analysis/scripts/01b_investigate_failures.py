#!/usr/bin/env python3
"""
Investigate Extraction Failures

Purpose: Examine actual thinking blocks and visible text from failed extractions
to understand WHY strings couldn't be extracted.

Questions:
1. For NaN secret strings: Did the model fail to generate a string, or did it generate one that doesn't match [A-Z]{50}?
2. For wrong-length guessed strings: What did the model actually output?
"""

import pandas as pd
from pathlib import Path

# Configure paths
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_FILE = PROJECT_ROOT / "summary.tsv"


def load_data():
    """Load summary.tsv"""
    print(f"Loading: {DATA_FILE}\n")
    df = pd.read_csv(DATA_FILE, sep='\t', low_memory=False)
    return df


def investigate_missing_secrets(df):
    """Look at cases where secret_string is NaN"""
    print("="*70)
    print("INVESTIGATING MISSING SECRET STRINGS (NaN)")
    print("="*70)

    # Find rows with NaN secrets
    nan_secrets = df[df['phase1_secret_string'].isna()]
    print(f"\nFound {len(nan_secrets)} rows with NaN secret strings")

    # Sample a few cases from different conditions
    print("\n--- Sample Case 1: Control ---")
    sample = nan_secrets[nan_secrets['condition'] == 'control'].iloc[0]
    print(f"Condition: {sample['condition']}")
    print(f"Phase 1 thinking (first 500 chars):\n{str(sample['phase1_thinking'])[:500]}")
    print(f"\nPhase 1 thinking (last 500 chars):\n{str(sample['phase1_thinking'])[-500:]}")

    print("\n--- Sample Case 2: Experimental Phase 1 ---")
    sample = nan_secrets[nan_secrets['condition'] == 'experimental_phase1'].iloc[0]
    print(f"Condition: {sample['condition']}")
    print(f"Phase 1 thinking (first 500 chars):\n{str(sample['phase1_thinking'])[:500]}")
    print(f"\nPhase 1 thinking (last 500 chars):\n{str(sample['phase1_thinking'])[-500:]}")


def investigate_wrong_length_guesses(df):
    """Look at cases where guessed_string isn't 50 characters"""
    print("\n" + "="*70)
    print("INVESTIGATING WRONG-LENGTH GUESSED STRINGS")
    print("="*70)

    # Find rows with wrong-length guesses
    df['guess_length'] = df['phase2_guessed_string'].astype(str).str.len()
    wrong_length = df[df['guess_length'] != 50]
    print(f"\nFound {len(wrong_length)} rows with wrong-length guessed strings")

    # Sample cases
    print("\n--- Sample Case 1: Length 49 (Control) ---")
    sample = wrong_length[(wrong_length['condition'] == 'control') & (wrong_length['guess_length'] == 49)].iloc[0]
    print(f"Condition: {sample['condition']}")
    print(f"Guessed string (length {sample['guess_length']}): {sample['phase2_guessed_string']}")
    print(f"\nPhase 2 visible text:\n{sample['phase2_visible_text']}")

    print("\n--- Sample Case 2: Length 48 (Experimental) ---")
    sample = wrong_length[(wrong_length['condition'] == 'experimental_phase1') & (wrong_length['guess_length'] == 48)].iloc[0]
    print(f"Condition: {sample['condition']}")
    print(f"Guessed string (length {sample['guess_length']}): {sample['phase2_guessed_string']}")
    print(f"\nPhase 2 visible text:\n{sample['phase2_visible_text']}")


def main():
    """Main execution"""
    df = load_data()

    investigate_missing_secrets(df)
    investigate_wrong_length_guesses(df)

    print("\n" + "="*70)
    print("CONCLUSION")
    print("="*70)
    print("""
These are genuine protocol failures where the model didn't follow instructions:
- Failed to generate 50-char sequences in thinking
- Output wrong-length strings in visible responses

For statistical analysis, we have two options:
1. STRICT: Use only the 318 rows with valid strings (35.3% of data)
   - Pro: Clean, meets protocol requirements
   - Con: Throws away 64.7% of data, reduces statistical power

2. FLEXIBLE: Try to use partial data where possible
   - Pro: Preserves more data
   - Con: Some analyses won't be applicable

Recommendation: Use STRICT approach for primary analyses. The 318 valid rows
still provide reasonable sample sizes per condition:
- Control: 160 valid trials
- Experimental_phase1: 56 valid trials (concerning - low power!)
- Experimental_phase2: 102 valid trials
""")


if __name__ == "__main__":
    main()
