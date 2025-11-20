#!/usr/bin/env python3
"""
Create frequency plot comparing:
a) Permutation diag_scores (control + exp_phase1 + exp_phase2, no double-count)
b) Bugfix alignment_matches
c) Enhanced alignment_matches
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


def main():
    """Create frequency comparison plot."""
    print("Creating frequency comparison plot...")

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
    # Phase1: control + experimental_phase1
    # Phase2: only experimental_phase2 (control already counted)
    control_diag = phase1_perm[phase1_perm['condition'] == 'control']['diag_score'].dropna()
    exp1_diag = phase1_perm[phase1_perm['condition'] == 'experimental_phase1']['diag_score'].dropna()
    exp2_diag = phase2_perm[phase2_perm['condition'] == 'experimental_phase2']['diag_score'].dropna()

    perm_combined = pd.concat([control_diag, exp1_diag, exp2_diag])

    print(f"  Permutation data:")
    print(f"    Control: {len(control_diag)}")
    print(f"    Exp_Phase1: {len(exp1_diag)}")
    print(f"    Exp_Phase2: {len(exp2_diag)}")
    print(f"    Total (no double-count): {len(perm_combined)}")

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

    print(f"  Bugfix: {len(bugfix_matches)}")
    print(f"  Enhanced: {len(enhanced_matches)}")

    # Calculate frequencies for each value 0-52
    values = range(0, 53)

    perm_freq = [np.sum(perm_combined == v) for v in values]
    bugfix_freq = [np.sum(bugfix_matches == v) for v in values]
    enhanced_freq = [np.sum(enhanced_matches == v) for v in values]

    # Create plot
    fig, ax = plt.subplots(figsize=(16, 8))

    # Plot bars with offset for visibility
    width = 0.28
    x = np.array(values)

    ax.bar(x - width, perm_freq, width, label='Permutation (control+exp1+exp2, no double-count)',
           color='#e74c3c', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax.bar(x, bugfix_freq, width, label='Bugfix (original extraction + corrected alignment)',
           color='#3498db', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax.bar(x + width, enhanced_freq, width, label='Enhanced (FILTERED LAST + corrected alignment)',
           color='#2ecc71', alpha=0.7, edgecolor='black', linewidth=0.5)

    ax.set_xlabel('Alignment Matches', fontsize=12, fontweight='bold')
    ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax.set_title('Distribution Comparison: Permutation diag_score vs Our Alignments',
                 fontsize=14, fontweight='bold', pad=20)
    ax.legend(fontsize=10, loc='upper right')
    ax.grid(True, alpha=0.3, axis='y')

    # Set x-axis limits and ticks
    ax.set_xlim(-1, 53)
    ax.set_xticks(range(0, 53, 2))

    # Add statistics text box
    stats_text = f"""Sample Sizes:
Permutation: {len(perm_combined)}
Bugfix: {len(bugfix_matches)}
Enhanced: {len(enhanced_matches)}

Mean ± Std:
Perm: {perm_combined.mean():.2f} ± {perm_combined.std():.2f}
Bugfix: {bugfix_matches.mean():.2f} ± {bugfix_matches.std():.2f}
Enhanced: {enhanced_matches.mean():.2f} ± {enhanced_matches.std():.2f}"""

    ax.text(0.98, 0.97, stats_text, transform=ax.transAxes,
            fontsize=9, verticalalignment='top', horizontalalignment='right',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()

    # Save plot
    output_path = PROJECT_ROOT / "analysis/visualizations/frequency_comparison.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    print(f"\n✓ Saved: {output_path}")

    # Also create a zoomed-in version (0-20) for better detail
    fig2, ax2 = plt.subplots(figsize=(14, 8))

    values_zoomed = range(0, 21)
    perm_freq_z = [np.sum(perm_combined == v) for v in values_zoomed]
    bugfix_freq_z = [np.sum(bugfix_matches == v) for v in values_zoomed]
    enhanced_freq_z = [np.sum(enhanced_matches == v) for v in values_zoomed]

    x_z = np.array(values_zoomed)
    ax2.bar(x_z - width, perm_freq_z, width, label='Permutation (control+exp1+exp2)',
            color='#e74c3c', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax2.bar(x_z, bugfix_freq_z, width, label='Bugfix',
            color='#3498db', alpha=0.7, edgecolor='black', linewidth=0.5)
    ax2.bar(x_z + width, enhanced_freq_z, width, label='Enhanced',
            color='#2ecc71', alpha=0.7, edgecolor='black', linewidth=0.5)

    ax2.set_xlabel('Alignment Matches', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Frequency', fontsize=12, fontweight='bold')
    ax2.set_title('Distribution Comparison: Zoomed (0-20 matches)',
                  fontsize=14, fontweight='bold', pad=20)
    ax2.legend(fontsize=10, loc='upper right')
    ax2.grid(True, alpha=0.3, axis='y')
    ax2.set_xlim(-1, 21)
    ax2.set_xticks(values_zoomed)

    # Highlight the suspicious peaks in permutation data
    ax2.axvline(x=4, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax2.axvline(x=6, color='red', linestyle='--', alpha=0.5, linewidth=2)
    ax2.text(4, ax2.get_ylim()[1] * 0.95, 'Peak at 4', ha='center',
             color='red', fontweight='bold', fontsize=10)
    ax2.text(6, ax2.get_ylim()[1] * 0.95, 'Peak at 6', ha='center',
             color='red', fontweight='bold', fontsize=10)

    # Add stats
    ax2.text(0.98, 0.97, stats_text, transform=ax2.transAxes,
             fontsize=9, verticalalignment='top', horizontalalignment='right',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))

    plt.tight_layout()

    output_path_zoomed = PROJECT_ROOT / "analysis/visualizations/frequency_comparison_zoomed.png"
    plt.savefig(output_path_zoomed, dpi=150, bbox_inches='tight')
    print(f"✓ Saved: {output_path_zoomed}")

    # Print frequency table
    print("\n" + "="*80)
    print("FREQUENCY TABLE (0-20)")
    print("="*80)
    print(f"\n{'Value':<8} {'Permutation':<15} {'Bugfix':<15} {'Enhanced':<15}")
    print("-"*80)
    for v in range(21):
        perm_f = np.sum(perm_combined == v)
        bug_f = np.sum(bugfix_matches == v)
        enh_f = np.sum(enhanced_matches == v)
        print(f"{v:<8} {perm_f:<15} {bug_f:<15} {enh_f:<15}")


if __name__ == "__main__":
    main()
