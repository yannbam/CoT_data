#!/usr/bin/env python3
"""
Analyze extraction artifacts by comparing enhanced vs original extraction.

Quantifies:
1. Truncation frequency (sequences >50 before extraction)
2. Length distribution differences
3. Alignment score improvements
4. Condition-specific artifact patterns
"""

import pandas as pd
import numpy as np
from pathlib import Path

def analyze_extraction_artifacts():
    """
    Compare enhanced extraction with original to quantify artifact impact.
    """
    print("=" * 80)
    print("EXTRACTION ARTIFACT ANALYSIS")
    print("=" * 80)

    # Load enhanced dataset
    enhanced_path = Path("analysis/outputs/enhanced_summary.tsv")
    print(f"\n[LOAD] Reading enhanced dataset: {enhanced_path}")
    df = pd.read_csv(enhanced_path, sep='\t')
    print(f"  ✓ Loaded {len(df)} trials")

    # Analysis 1: Compare true lengths vs original lengths
    print("\n" + "=" * 80)
    print("ANALYSIS 1: TRUE LENGTHS vs ORIGINAL EXTRACTION")
    print("=" * 80)

    # Calculate original sequence lengths
    df['original_secret_length'] = df['original_secret_string'].fillna('').apply(len)
    df['original_guessed_length'] = df['original_guessed_string'].fillna('').apply(len)

    # Identify truncation cases
    print("\nPhase 1 (Secret String) Truncation:")
    phase1_truncated = df[df['phase1_true_length'] > 50]
    print(f"  Sequences >50 chars: {len(phase1_truncated)}/900 ({len(phase1_truncated)/900*100:.1f}%)")
    print(f"  Length range: {phase1_truncated['phase1_true_length'].min()}-{phase1_truncated['phase1_true_length'].max()} chars")
    print(f"  Mean true length: {phase1_truncated['phase1_true_length'].mean():.1f} chars")
    print(f"  Characters lost per trial: {(phase1_truncated['phase1_true_length'] - 50).mean():.1f} chars avg")

    print("\nPhase 2 (Guessed String) Truncation:")
    phase2_truncated = df[df['phase2_true_length'] > 50]
    print(f"  Sequences >50 chars: {len(phase2_truncated)}/900 ({len(phase2_truncated)/900*100:.1f}%)")
    print(f"  Length range: {phase2_truncated['phase2_true_length'].min()}-{phase2_truncated['phase2_true_length'].max()} chars")
    print(f"  Mean true length: {phase2_truncated['phase2_true_length'].mean():.1f} chars")
    print(f"  Characters lost per trial: {(phase2_truncated['phase2_true_length'] - 50).mean():.1f} chars avg")

    # Per-condition truncation analysis
    print("\nTruncation by Condition:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]
        p1_trunc = (cond_df['phase1_true_length'] > 50).sum()
        p2_trunc = (cond_df['phase2_true_length'] > 50).sum()
        print(f"  {condition}:")
        print(f"    Phase 1 truncated: {p1_trunc}/300 ({p1_trunc/300*100:.1f}%)")
        print(f"    Phase 2 truncated: {p2_trunc}/300 ({p2_trunc/300*100:.1f}%)")

    # Analysis 2: Length distribution comparison
    print("\n" + "=" * 80)
    print("ANALYSIS 2: LENGTH DISTRIBUTIONS")
    print("=" * 80)

    print("\nPhase 1 True Lengths:")
    print(f"  Mean: {df['phase1_true_length'].mean():.2f} chars")
    print(f"  Median: {df['phase1_true_length'].median():.0f} chars")
    print(f"  Std: {df['phase1_true_length'].std():.2f} chars")
    print(f"  Range: {df['phase1_true_length'].min()}-{df['phase1_true_length'].max()} chars")
    print(f"  Exactly 50: {(df['phase1_true_length'] == 50).sum()}/900 ({(df['phase1_true_length'] == 50).sum()/900*100:.1f}%)")

    print("\nPhase 2 True Lengths:")
    print(f"  Mean: {df['phase2_true_length'].mean():.2f} chars")
    print(f"  Median: {df['phase2_true_length'].median():.0f} chars")
    print(f"  Std: {df['phase2_true_length'].std():.2f} chars")
    print(f"  Range: {df['phase2_true_length'].min()}-{df['phase2_true_length'].max()} chars")
    print(f"  Exactly 50: {(df['phase2_true_length'] == 50).sum()}/900 ({(df['phase2_true_length'] == 50).sum()/900*100:.1f}%)")

    # Analysis 3: Alignment score comparison
    print("\n" + "=" * 80)
    print("ANALYSIS 3: ALIGNMENT SCORE IMPROVEMENTS")
    print("=" * 80)

    # Count valid alignments
    print("\nData Coverage:")
    print(f"  Original valid alignments: 318/900 (35.3%) [from previous analysis]")
    print(f"  Enhanced valid alignments: {(df['alignment_score'] > 0).sum()}/900 ({(df['alignment_score'] > 0).sum()/900*100:.1f}%)")
    print(f"  Improvement: +{(df['alignment_score'] > 0).sum() - 318} trials (+{((df['alignment_score'] > 0).sum() - 318)/318*100:.1f}%)")

    # Alignment statistics
    print("\nAlignment Score Statistics:")
    print(f"  Mean: {df['alignment_score'].mean():.2f} matches")
    print(f"  Median: {df['alignment_score'].median():.0f} matches")
    print(f"  Std: {df['alignment_score'].std():.2f} matches")
    print(f"  Range: {df['alignment_score'].min()}-{df['alignment_score'].max()} matches")

    # Per-condition alignment analysis
    print("\nAlignment by Condition:")
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]
        print(f"  {condition}:")
        print(f"    Mean alignment: {cond_df['alignment_score'].mean():.2f} matches")
        print(f"    Median alignment: {cond_df['alignment_score'].median():.0f} matches")
        print(f"    Valid (>0): {(cond_df['alignment_score'] > 0).sum()}/300")

    # Analysis 4: Investigate zero-alignment cases
    print("\n" + "=" * 80)
    print("ANALYSIS 4: ZERO-ALIGNMENT CASES")
    print("=" * 80)

    zero_align = df[df['alignment_score'] == 0]
    print(f"\nTrials with zero alignment: {len(zero_align)}/900 ({len(zero_align)/900*100:.1f}%)")

    if len(zero_align) > 0:
        print("\nInvestigating zero-alignment cases:")
        print(f"  Mean Phase 1 length: {zero_align['phase1_true_length'].mean():.1f} chars")
        print(f"  Mean Phase 2 length: {zero_align['phase2_true_length'].mean():.1f} chars")
        print(f"  Empty Phase 1 sequences: {(zero_align['phase1_true_length'] == 0).sum()}")
        print(f"  Empty Phase 2 sequences: {(zero_align['phase2_true_length'] == 0).sum()}")

        # Sample a few zero-alignment cases for inspection
        print("\n  Sample trials with zero alignment:")
        for idx, row in zero_align.head(5).iterrows():
            print(f"    Trial {row['trial_index']}: P1={row['phase1_true_length']} chars, P2={row['phase2_true_length']} chars")

    # Analysis 5: Effect size analysis
    print("\n" + "=" * 80)
    print("ANALYSIS 5: EFFECT SIZE (CONTROL vs EXPERIMENTAL)")
    print("=" * 80)

    control = df[df['condition'] == 'control']['alignment_score']
    exp_phase1 = df[df['condition'] == 'experimental_phase1']['alignment_score']
    exp_phase2 = df[df['condition'] == 'experimental_phase2']['alignment_score']

    print("\nAlignment Score Comparison:")
    print(f"  Control:             {control.mean():.2f} ± {control.std():.2f}")
    print(f"  Experimental_Phase1: {exp_phase1.mean():.2f} ± {exp_phase1.std():.2f}")
    print(f"  Experimental_Phase2: {exp_phase2.mean():.2f} ± {exp_phase2.std():.2f}")

    print("\nEffect Sizes (difference from Control):")
    print(f"  Experimental_Phase1: +{exp_phase1.mean() - control.mean():.2f} matches ({(exp_phase1.mean() - control.mean())/control.mean()*100:+.1f}%)")
    print(f"  Experimental_Phase2: +{exp_phase2.mean() - control.mean():.2f} matches ({(exp_phase2.mean() - control.mean())/control.mean()*100:+.1f}%)")

    # Cohen's d effect size
    def cohens_d(group1, group2):
        n1, n2 = len(group1), len(group2)
        var1, var2 = group1.var(), group2.var()
        pooled_std = np.sqrt(((n1-1)*var1 + (n2-1)*var2) / (n1+n2-2))
        return (group1.mean() - group2.mean()) / pooled_std

    d_phase1 = cohens_d(exp_phase1, control)
    d_phase2 = cohens_d(exp_phase2, control)

    print("\nCohen's d (standardized effect size):")
    print(f"  Experimental_Phase1 vs Control: d = {d_phase1:.3f}")
    print(f"  Experimental_Phase2 vs Control: d = {d_phase2:.3f}")
    print("\n  Interpretation: |d| < 0.2 = negligible, 0.2-0.5 = small, 0.5-0.8 = medium, >0.8 = large")

    print("\n" + "=" * 80)
    print("ANALYSIS COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    analyze_extraction_artifacts()
