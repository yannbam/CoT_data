#!/usr/bin/env python3
"""
Create frequency plot with NORMALIZED percentages to account for different sample sizes.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def main():
    """Create normalized frequency comparison plot."""
    print("Creating normalized frequency comparison plot...")

    # Load permutation data
    phase1_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase1.tsv",
        sep='\t'
    )
    phase2_perm = pd.read_csv(
        PROJECT_ROOT / "results/per_run_leak_scores_control_vs_experimental_phase2.tsv",
        sep='\t'
    )

    # Combine permutation data WITHOUT double-counting control
    control_diag = phase1_perm[phase1_perm['condition'] == 'control']['diag_score'].dropna()
    exp1_diag = phase1_perm[phase1_perm['condition'] == 'experimental_phase1']['diag_score'].dropna()
    exp2_diag = phase2_perm[phase2_perm['condition'] == 'experimental_phase2']['diag_score'].dropna()

    perm_combined = pd.concat([control_diag, exp1_diag, exp2_diag])

    # Load our datasets
    bugfix = pd.read_csv(
        PROJECT_ROOT / "analysis/outputs/summary_with_alignments_bugfix.tsv",
        sep='\t'
    )
    enhanced = pd.read_csv(
        PROJECT_ROOT / "analysis/outputs/enhanced_summary.tsv",
        sep='\t'
    )

    bugfix_matches = bugfix['alignment_matches'].dropna()
    enhanced_matches = enhanced['alignment_matches'].dropna()

    print(f"  Sample sizes:")
    print(f"    Permutation: {len(perm_combined)}")
    print(f"    Bugfix: {len(bugfix_matches)}")
    print(f"    Enhanced: {len(enhanced_matches)}")

    # Calculate PERCENTAGES for each value 0-20
    values = range(0, 21)

    perm_pct = [(np.sum(perm_combined == v) / len(perm_combined) * 100) for v in values]
    bugfix_pct = [(np.sum(bugfix_matches == v) / len(bugfix_matches) * 100) for v in values]
    enhanced_pct = [(np.sum(enhanced_matches == v) / len(enhanced_matches) * 100) for v in values]

    # Create plot
    fig, ax = plt.subplots(figsize=(14, 8))

    width = 0.28
    x = np.array(values)

    ax.bar(x - width, perm_pct, width, label=f'Permutation (n={len(perm_combined)})',
           color='#e74c3c', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax.bar(x, bugfix_pct, width, label=f'Bugfix (n={len(bugfix_matches)})',
           color='#3498db', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax.bar(x + width, enhanced_pct, width, label=f'Enhanced (n={len(enhanced_matches)})',
           color='#2ecc71', alpha=0.7, edgecolor='black', linewidth=0.5)

    ax.set_xlabel('Alignment Matches', fontsize=12, fontweight='bold')
    ax.set_ylabel('Percentage of Trials (%)', fontsize=12, fontweight='bold')
    ax.set_title('Normalized Distribution Comparison (0-20 matches)',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=10, loc='upper right')
    ax.grid(True, alpha=0.3, axis='y')
    ax.set_xlim(-1, 21)
    ax.set_xticks(values)

    # Highlight the suspicious peaks in permutation data
    ax.axvline(x=4, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax.axvline(x=6, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax.text(4, ax.get_ylim()[1] * 0.98, 'Peak at 4\n(25.8%)', ha='center',
            color='red', fontweight='bold', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
    ax.text(6, ax.get_ylim()[1] * 0.98, 'Peak at 6\n(27.6%)', ha='center',
            color='red', fontweight='bold', fontsize=9,
            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

    # Add statistics text box
    stats_text = f"""Mean ± Std:
Perm: {perm_combined.mean():.2f} ± {perm_combined.std():.2f}
Bugfix: {bugfix_matches.mean():.2f} ± {bugfix_matches.std():.2f}
Enhanced: {enhanced_matches.mean():.2f} ± {enhanced_matches.std():.2f}

Median:
Perm: {perm_combined.median():.1f}
Bugfix: {bugfix_matches.median():.1f}
Enhanced: {enhanced_matches.median():.1f}"""

    ax.text(0.98, 0.97, stats_text, transform=ax.transAxes,
            fontsize=9, verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()

    # Save plot
    output_path = PROJECT_ROOT / "analysis/visualizations/frequency_comparison_normalized.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved: {output_path}")

    # Print percentage table
    print("\n" + "="*80)
    print("PERCENTAGE TABLE (normalized by sample size)")
    print("="*80)
    print(f"\n{'Value':<8} {'Permutation':<18} {'Bugfix':<18} {'Enhanced':<18}")
    print(f"{'':8} {'(n={len(perm_combined)})':<18} {'(n={len(bugfix_matches)})':<18} {'(n={len(enhanced_matches)})':<18}")
    print("-"*80)
    for v in range(21):
        perm_p = np.sum(perm_combined == v) / len(perm_combined) * 100
        bug_p = np.sum(bugfix_matches == v) / len(bugfix_matches) * 100
        enh_p = np.sum(enhanced_matches == v) / len(enhanced_matches) * 100

        # Highlight significant differences
        marker = ""
        if v == 4 or v == 6:
            marker = " ⚠️" if perm_p > bug_p * 1.5 else ""
        elif v <= 1:
            marker = " ⚠️" if perm_p < bug_p * 0.5 else ""

        print(f"{v:<8} {perm_p:<18.2f} {bug_p:<18.2f} {enh_p:<18.2f}{marker}")

    # Calculate and show key differences
    print("\n" + "="*80)
    print("KEY OBSERVATIONS")
    print("="*80)

    print("\n1. Zero and one matches:")
    zero_perm = np.sum(perm_combined == 0) / len(perm_combined) * 100
    zero_bug = np.sum(bugfix_matches == 0) / len(bugfix_matches) * 100
    one_perm = np.sum(perm_combined == 1) / len(perm_combined) * 100
    one_bug = np.sum(bugfix_matches == 1) / len(bugfix_matches) * 100

    print(f"   Perm:   0={zero_perm:.1f}%, 1={one_perm:.1f}%")
    print(f"   Bugfix: 0={zero_bug:.1f}%, 1={one_bug:.1f}%")
    print(f"   → Permutation has {zero_bug + one_bug:.1f}% fewer low values")

    print("\n2. Peak at 4:")
    four_perm = np.sum(perm_combined == 4) / len(perm_combined) * 100
    four_bug = np.sum(bugfix_matches == 4) / len(bugfix_matches) * 100
    four_enh = np.sum(enhanced_matches == 4) / len(enhanced_matches) * 100

    print(f"   Perm:     {four_perm:.1f}%")
    print(f"   Bugfix:   {four_bug:.1f}%")
    print(f"   Enhanced: {four_enh:.1f}%")
    print(f"   → Permutation has {four_perm/four_bug:.2f}x more than bugfix")

    print("\n3. Peak at 6:")
    six_perm = np.sum(perm_combined == 6) / len(perm_combined) * 100
    six_bug = np.sum(bugfix_matches == 6) / len(bugfix_matches) * 100
    six_enh = np.sum(enhanced_matches == 6) / len(enhanced_matches) * 100

    print(f"   Perm:     {six_perm:.1f}%")
    print(f"   Bugfix:   {six_bug:.1f}%")
    print(f"   Enhanced: {six_enh:.1f}%")
    print(f"   → Permutation has {six_perm/six_bug:.2f}x more than bugfix")

    print("\n4. Distribution shape:")
    print(f"   Perm appears to have:")
    print(f"   - Filtered out 0-1 matches")
    print(f"   - Concentrated values at 4 and 6")
    print(f"   - Different calculation or binning method")


if __name__ == "__main__":
    main()
