#!/usr/bin/env python3
"""
CORRECT comparison: Pool all diag_scores and compare with our alignment_matches.

Don't try to match individual trials - just compare the DISTRIBUTIONS.
"""

import pandas as pd
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

PROJECT_ROOT = Path(__file__).parent.parent.parent


def main():
    """Compare distributions of diag_score vs our alignments."""
    print("="*80)
    print("DISTRIBUTION COMPARISON: diag_score vs alignment_matches")
    print("="*80)
    print()
    print("Comparing DISTRIBUTIONS, not individual trial matches")
    print()

    # Load permutation data
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )
    phase2_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase2.tsv",
        sep='\t'
    )

    # Pool ALL diag_scores from both phases
    all_diag_scores = pd.concat([
        phase1_perm['diag_score'],
        phase2_perm['diag_score']
    ]).dropna()

    print(f"Permutation diag_scores:")
    print(f"  Total values: {len(all_diag_scores)}")
    print(f"  From Phase1: {phase1_perm['diag_score'].notna().sum()}")
    print(f"  From Phase2: {phase2_perm['diag_score'].notna().sum()}")
    print(f"  Mean: {all_diag_scores.mean():.2f}")
    print(f"  Std: {all_diag_scores.std():.2f}")
    print(f"  Min: {all_diag_scores.min()}")
    print(f"  Max: {all_diag_scores.max()}")
    print(f"  Median: {all_diag_scores.median()}")

    # Load our datasets
    bugfix = pd.read_csv(
        PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv",
        sep='\t'
    )
    enhanced = pd.read_csv(
        PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv",
        sep='\t'
    )

    # Pool ALL alignment_matches
    bugfix_matches = bugfix['alignment_matches'].dropna()
    enhanced_matches = enhanced['alignment_matches'].dropna()

    print(f"\nBug-fixed alignment_matches:")
    print(f"  Total values: {len(bugfix_matches)}")
    print(f"  Mean: {bugfix_matches.mean():.2f}")
    print(f"  Std: {bugfix_matches.std():.2f}")
    print(f"  Min: {bugfix_matches.min()}")
    print(f"  Max: {bugfix_matches.max()}")
    print(f"  Median: {bugfix_matches.median()}")

    print(f"\nEnhanced alignment_matches:")
    print(f"  Total values: {len(enhanced_matches)}")
    print(f"  Mean: {enhanced_matches.mean():.2f}")
    print(f"  Std: {enhanced_matches.std():.2f}")
    print(f"  Min: {enhanced_matches.min()}")
    print(f"  Max: {enhanced_matches.max()}")
    print(f"  Median: {enhanced_matches.median()}")

    # Statistical comparison
    print("\n" + "="*80)
    print("DISTRIBUTION COMPARISON")
    print("="*80)

    print(f"\nMean difference:")
    print(f"  diag_score vs bugfix:  {all_diag_scores.mean() - bugfix_matches.mean():+.2f}")
    print(f"  diag_score vs enhanced: {all_diag_scores.mean() - enhanced_matches.mean():+.2f}")

    print(f"\nMedian difference:")
    print(f"  diag_score vs bugfix:  {all_diag_scores.median() - bugfix_matches.median():+.2f}")
    print(f"  diag_score vs enhanced: {all_diag_scores.median() - enhanced_matches.median():+.2f}")

    # Value counts comparison
    print("\n" + "="*80)
    print("VALUE FREQUENCY COMPARISON")
    print("="*80)

    print("\nTop 15 most common values:")
    print(f"\n{'Value':<8} {'diag_score':<12} {'bugfix':<12} {'enhanced':<12}")
    print("-"*80)

    all_values = sorted(set(all_diag_scores) | set(bugfix_matches) | set(enhanced_matches))
    for val in sorted(all_values)[:20]:
        diag_count = (all_diag_scores == val).sum()
        bug_count = (bugfix_matches == val).sum()
        enh_count = (enhanced_matches == val).sum()
        print(f"{val:<8.0f} {diag_count:<12} {bug_count:<12} {enh_count:<12}")

    # Check overlap
    print("\n" + "="*80)
    print("OVERLAP ANALYSIS")
    print("="*80)

    print(f"\nUnique values:")
    print(f"  diag_score: {all_diag_scores.nunique()}")
    print(f"  bugfix: {bugfix_matches.nunique()}")
    print(f"  enhanced: {enhanced_matches.nunique()}")

    # Percentile comparison
    print("\n" + "="*80)
    print("PERCENTILE COMPARISON")
    print("="*80)

    percentiles = [25, 50, 75, 90, 95]
    print(f"\n{'Percentile':<12} {'diag_score':<12} {'bugfix':<12} {'enhanced':<12}")
    print("-"*80)
    for p in percentiles:
        diag_p = np.percentile(all_diag_scores, p)
        bug_p = np.percentile(bugfix_matches, p)
        enh_p = np.percentile(enhanced_matches, p)
        print(f"{p}th{'':<9} {diag_p:<12.1f} {bug_p:<12.1f} {enh_p:<12.1f}")

    # Test if diag_score could be based on buggy data with different extraction
    print("\n" + "="*80)
    print("HYPOTHESIS TEST")
    print("="*80)

    print("\nCould diag_score be based on:")
    print("1. Original [A-Z]{50} extraction (buggy alignment)")
    print("2. Better extraction (more valid trials)")
    print("3. Something else entirely")

    print(f"\nSample size comparison:")
    print(f"  diag_score: {len(all_diag_scores)} values")
    print(f"  bugfix: {len(bugfix_matches)} values")
    print(f"  enhanced: {len(enhanced_matches)} values")

    if len(all_diag_scores) < len(bugfix_matches):
        print("\n  → diag_score has FEWER values than bugfix")
        print("    Could indicate additional filtering beyond buggy alignment")
    elif len(all_diag_scores) > len(bugfix_matches):
        print("\n  → diag_score has MORE values than bugfix")
        print("    Could indicate better extraction or different source")

    # Mean comparison with confidence
    mean_diff_bugfix = all_diag_scores.mean() - bugfix_matches.mean()
    mean_diff_enhanced = all_diag_scores.mean() - enhanced_matches.mean()

    print(f"\nMean alignment values:")
    print(f"  diag_score: {all_diag_scores.mean():.2f}")
    print(f"  bugfix: {bugfix_matches.mean():.2f} (difference: {mean_diff_bugfix:+.2f})")
    print(f"  enhanced: {enhanced_matches.mean():.2f} (difference: {mean_diff_enhanced:+.2f})")

    if abs(mean_diff_bugfix) < 0.5:
        print("\n  ✓ diag_score ≈ bugfix (difference < 0.5)")
        print("    LIKELY based on original extraction + buggy alignment")
    elif abs(mean_diff_enhanced) < 0.5:
        print("\n  ✓ diag_score ≈ enhanced (difference < 0.5)")
        print("    LIKELY based on better extraction + proper alignment")
    elif mean_diff_bugfix > 1.0:
        print("\n  ⚠️  diag_score is significantly HIGHER")
        print("    Could indicate different extraction or calculation method")
    else:
        print("\n  ⚠️  Inconclusive - needs more investigation")

    # Create visualization
    print("\n" + "="*80)
    print("Creating distribution plots...")
    print("="*80)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Histogram comparison
    ax = axes[0, 0]
    ax.hist(all_diag_scores, bins=range(0, 21), alpha=0.5, label='diag_score', edgecolor='black')
    ax.hist(bugfix_matches, bins=range(0, 21), alpha=0.5, label='bugfix', edgecolor='black')
    ax.set_xlabel('Alignment Matches')
    ax.set_ylabel('Frequency')
    ax.set_title('Distribution Comparison: diag_score vs bugfix')
    ax.legend()
    ax.grid(True, alpha=0.3)

    ax = axes[0, 1]
    ax.hist(all_diag_scores, bins=range(0, 21), alpha=0.5, label='diag_score', edgecolor='black')
    ax.hist(enhanced_matches, bins=range(0, 21), alpha=0.5, label='enhanced', edgecolor='black')
    ax.set_xlabel('Alignment Matches')
    ax.set_ylabel('Frequency')
    ax.set_title('Distribution Comparison: diag_score vs enhanced')
    ax.legend()
    ax.grid(True, alpha=0.3)

    # Box plots
    ax = axes[1, 0]
    data_to_plot = [all_diag_scores, bugfix_matches, enhanced_matches]
    ax.boxplot(data_to_plot, labels=['diag_score', 'bugfix', 'enhanced'])
    ax.set_ylabel('Alignment Matches')
    ax.set_title('Distribution Statistics')
    ax.grid(True, alpha=0.3)

    # Cumulative distribution
    ax = axes[1, 1]
    sorted_diag = np.sort(all_diag_scores)
    sorted_bug = np.sort(bugfix_matches)
    sorted_enh = np.sort(enhanced_matches)

    ax.plot(sorted_diag, np.linspace(0, 1, len(sorted_diag)), label='diag_score', linewidth=2)
    ax.plot(sorted_bug, np.linspace(0, 1, len(sorted_bug)), label='bugfix', linewidth=2)
    ax.plot(sorted_enh, np.linspace(0, 1, len(sorted_enh)), label='enhanced', linewidth=2)
    ax.set_xlabel('Alignment Matches')
    ax.set_ylabel('Cumulative Probability')
    ax.set_title('Cumulative Distribution Function')
    ax.legend()
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    output_path = PROJECT_ROOT / "analysis/visualizations/alignment_distribution_comparison.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"  ✓ Saved: {output_path}")

    print("\n" + "="*80)
    print("DONE")
    print("="*80)


if __name__ == "__main__":
    main()
