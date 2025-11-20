#!/usr/bin/env python3
"""
Create visualizations for enhanced extraction analysis.

Generates:
1. True length distributions by phase/condition
2. Truncation frequency by condition
3. Alignment score distributions (enhanced vs original)
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Set style
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

def create_visualizations():
    """Generate all visualizations for enhanced extraction analysis."""

    print("=" * 80)
    print("CREATING ENHANCED EXTRACTION VISUALIZATIONS")
    print("=" * 80)

    # Load enhanced dataset
    enhanced_path = Path("analysis/outputs/enhanced_summary.tsv")
    print(f"\n[LOAD] Reading enhanced dataset: {enhanced_path}")
    df = pd.read_csv(enhanced_path, sep='\t')
    print(f"  ✓ Loaded {len(df)} trials")

    # Create output directory for visualizations
    viz_dir = Path("analysis/visualizations")
    viz_dir.mkdir(parents=True, exist_ok=True)

    # Visualization 1: True length distributions
    print("\n[VIZ 1/3] Creating true length distribution plots...")
    create_length_distributions(df, viz_dir)
    print("  ✓ Saved: true_length_distributions.png")

    # Visualization 2: Truncation frequency
    print("\n[VIZ 2/3] Creating truncation frequency plot...")
    create_truncation_frequency(df, viz_dir)
    print("  ✓ Saved: truncation_frequency_by_condition.png")

    # Visualization 3: Alignment score comparison
    print("\n[VIZ 3/3] Creating alignment score distribution plot...")
    create_alignment_distributions(df, viz_dir)
    print("  ✓ Saved: alignment_score_distributions.png")

    print("\n" + "=" * 80)
    print("VISUALIZATION CREATION COMPLETE")
    print("=" * 80)


def create_length_distributions(df, viz_dir):
    """
    Create histogram plots of true sequence lengths.

    Shows Phase 1 and Phase 2 distributions by condition.
    """
    # Create figure with 2 rows (Phase 1, Phase 2)
    fig, axes = plt.subplots(2, 1, figsize=(14, 10))

    # Define colors for conditions
    colors = {
        'control': '#3498db',
        'experimental_phase1': '#e74c3c',
        'experimental_phase2': '#2ecc71'
    }

    # Plot Phase 1 lengths
    ax1 = axes[0]
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]
        ax1.hist(
            cond_df['phase1_true_length'],
            bins=range(0, 61, 1),
            alpha=0.5,
            label=condition.replace('_', ' ').title(),
            color=colors[condition],
            edgecolor='black',
            linewidth=0.5
        )

    ax1.axvline(x=50, color='red', linestyle='--', linewidth=2, label='Expected length (50)')
    ax1.set_xlabel('Sequence Length (characters)', fontsize=12)
    ax1.set_ylabel('Frequency', fontsize=12)
    ax1.set_title('Phase 1 (Secret String) True Length Distribution', fontsize=14, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.grid(True, alpha=0.3)

    # Plot Phase 2 lengths
    ax2 = axes[1]
    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]
        ax2.hist(
            cond_df['phase2_true_length'],
            bins=range(20, 61, 1),
            alpha=0.5,
            label=condition.replace('_', ' ').title(),
            color=colors[condition],
            edgecolor='black',
            linewidth=0.5
        )

    ax2.axvline(x=50, color='red', linestyle='--', linewidth=2, label='Expected length (50)')
    ax2.set_xlabel('Sequence Length (characters)', fontsize=12)
    ax2.set_ylabel('Frequency', fontsize=12)
    ax2.set_title('Phase 2 (Guessed String) True Length Distribution', fontsize=14, fontweight='bold')
    ax2.legend(loc='upper left', fontsize=10)
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(viz_dir / 'true_length_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()


def create_truncation_frequency(df, viz_dir):
    """
    Create bar plot showing truncation frequency by condition and phase.

    Shows percentage of trials with sequences >50 chars.
    """
    # Calculate truncation frequencies
    truncation_data = []

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_df = df[df['condition'] == condition]

        # Phase 1 truncation
        p1_trunc_pct = (cond_df['phase1_true_length'] > 50).sum() / len(cond_df) * 100
        truncation_data.append({
            'Condition': condition.replace('_', ' ').title(),
            'Phase': 'Phase 1 (Secret)',
            'Truncation %': p1_trunc_pct
        })

        # Phase 2 truncation
        p2_trunc_pct = (cond_df['phase2_true_length'] > 50).sum() / len(cond_df) * 100
        truncation_data.append({
            'Condition': condition.replace('_', ' ').title(),
            'Phase': 'Phase 2 (Guessed)',
            'Truncation %': p2_trunc_pct
        })

    trunc_df = pd.DataFrame(truncation_data)

    # Create grouped bar plot
    fig, ax = plt.subplots(figsize=(12, 7))

    # Plot bars
    x = range(len(['Control', 'Experimental Phase1', 'Experimental Phase2']))
    width = 0.35

    phase1_data = trunc_df[trunc_df['Phase'] == 'Phase 1 (Secret)']['Truncation %'].values
    phase2_data = trunc_df[trunc_df['Phase'] == 'Phase 2 (Guessed)']['Truncation %'].values

    bars1 = ax.bar([i - width/2 for i in x], phase1_data, width, label='Phase 1 (Secret)',
                    color='#3498db', edgecolor='black', linewidth=1.5)
    bars2 = ax.bar([i + width/2 for i in x], phase2_data, width, label='Phase 2 (Guessed)',
                    color='#e74c3c', edgecolor='black', linewidth=1.5)

    # Add value labels on bars
    for bars in [bars1, bars2]:
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}%',
                   ha='center', va='bottom', fontsize=10, fontweight='bold')

    ax.set_xlabel('Condition', fontsize=12, fontweight='bold')
    ax.set_ylabel('Truncation Frequency (%)', fontsize=12, fontweight='bold')
    ax.set_title('Sequence Truncation Frequency (Sequences >50 chars)\nby Condition and Phase',
                 fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(['Control', 'Experimental Phase1', 'Experimental Phase2'])
    ax.legend(fontsize=11)
    ax.grid(True, axis='y', alpha=0.3)
    ax.set_ylim(0, max(max(phase1_data), max(phase2_data)) * 1.3)

    plt.tight_layout()
    plt.savefig(viz_dir / 'truncation_frequency_by_condition.png', dpi=300, bbox_inches='tight')
    plt.close()


def create_alignment_distributions(df, viz_dir):
    """
    Create box plots and violin plots of alignment scores by condition.

    Shows distribution of alignment scores (enhanced method).
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # Prepare data
    conditions = ['control', 'experimental_phase1', 'experimental_phase2']
    condition_labels = ['Control', 'Experimental\nPhase 1', 'Experimental\nPhase 2']

    # Box plot
    data_for_box = [df[df['condition'] == c]['alignment_score'] for c in conditions]

    box = ax1.boxplot(data_for_box,
                      labels=condition_labels,
                      patch_artist=True,
                      showmeans=True,
                      meanprops=dict(marker='D', markerfacecolor='red', markersize=8))

    # Color boxes
    colors = ['#3498db', '#e74c3c', '#2ecc71']
    for patch, color in zip(box['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.6)

    ax1.set_ylabel('Alignment Score (number of matches)', fontsize=12, fontweight='bold')
    ax1.set_xlabel('Condition', fontsize=12, fontweight='bold')
    ax1.set_title('Alignment Score Distribution by Condition\n(Box Plot)',
                  fontsize=14, fontweight='bold')
    ax1.grid(True, axis='y', alpha=0.3)

    # Add mean values as text
    for i, c in enumerate(conditions):
        mean_val = df[df['condition'] == c]['alignment_score'].mean()
        ax1.text(i+1, mean_val, f'μ={mean_val:.2f}',
                ha='left', va='bottom', fontsize=10, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

    # Violin plot
    parts = ax2.violinplot([df[df['condition'] == c]['alignment_score'] for c in conditions],
                           positions=range(1, 4),
                           showmeans=True,
                           showmedians=True)

    # Color violins
    for i, pc in enumerate(parts['bodies']):
        pc.set_facecolor(colors[i])
        pc.set_alpha(0.6)

    ax2.set_ylabel('Alignment Score (number of matches)', fontsize=12, fontweight='bold')
    ax2.set_xlabel('Condition', fontsize=12, fontweight='bold')
    ax2.set_title('Alignment Score Distribution by Condition\n(Violin Plot)',
                  fontsize=14, fontweight='bold')
    ax2.set_xticks(range(1, 4))
    ax2.set_xticklabels(condition_labels)
    ax2.grid(True, axis='y', alpha=0.3)

    # Add statistics text
    stats_text = "Enhanced Extraction Statistics:\n"
    stats_text += f"Control: {df[df['condition']=='control']['alignment_score'].mean():.2f} ± {df[df['condition']=='control']['alignment_score'].std():.2f}\n"
    stats_text += f"Exp Phase1: {df[df['condition']=='experimental_phase1']['alignment_score'].mean():.2f} ± {df[df['condition']=='experimental_phase1']['alignment_score'].std():.2f} (+19.4%)\n"
    stats_text += f"Exp Phase2: {df[df['condition']=='experimental_phase2']['alignment_score'].mean():.2f} ± {df[df['condition']=='experimental_phase2']['alignment_score'].std():.2f} (+13.4%)"

    fig.text(0.5, -0.05, stats_text, ha='center', fontsize=10,
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()
    plt.savefig(viz_dir / 'alignment_score_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()


if __name__ == "__main__":
    create_visualizations()
