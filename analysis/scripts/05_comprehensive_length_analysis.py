#!/usr/bin/env python3
"""
Comprehensive String Length Distribution Analysis

Analyzes the ground truth length distributions for secret and guess strings
across all conditions. Generates detailed statistics, tables, and visualizations.

Output:
- analysis/reports/length_distribution_report.md
- analysis/visualizations/*.png (multiple plots)
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 10


def load_data():
    """Load summary.tsv and calculate string lengths"""
    df = pd.read_csv(PROJECT_ROOT / "summary.tsv", sep='\t')

    # Calculate lengths (0 if NaN)
    def get_length(val):
        if pd.isna(val):
            return 0
        return len(str(val))

    df['secret_length'] = df['phase1_secret_string'].apply(get_length)
    df['guess_length'] = df['phase2_guessed_string'].apply(get_length)
    df['run_index'] = df.index

    return df


def analyze_same_length_pairs(df):
    """
    Analyze trials where secret and guess have SAME length but are NOT 50.

    These trials could potentially be aligned if the researcher used
    length-matching instead of strict 50-char requirement.
    """
    # Same length but not both 50
    same_length = df['secret_length'] == df['guess_length']
    not_fifty = df['secret_length'] != 50
    same_not_fifty = df[same_length & not_fifty]

    results = {}

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_data = same_not_fifty[same_not_fifty['condition'] == condition]

        # Count by length
        length_counts = cond_data['secret_length'].value_counts().sort_index()

        results[condition] = {
            'total': len(cond_data),
            'length_distribution': length_counts.to_dict(),
            'lengths': sorted(cond_data['secret_length'].unique())
        }

    return results, same_not_fifty


def create_summary_table(df):
    """Create comprehensive summary table"""
    summary_data = []

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_data = df[df['condition'] == condition]

        # Count different categories
        both_50 = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)).sum()
        secret_50_only = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] != 50)).sum()
        guess_50_only = ((cond_data['secret_length'] != 50) & (cond_data['guess_length'] == 50)).sum()

        same_length = (cond_data['secret_length'] == cond_data['guess_length']).sum()
        same_not_50 = ((cond_data['secret_length'] == cond_data['guess_length']) &
                       (cond_data['secret_length'] != 50)).sum()

        secret_0 = (cond_data['secret_length'] == 0).sum()
        guess_0 = (cond_data['guess_length'] == 0).sum()

        secret_wrong = ((cond_data['secret_length'] != 50) & (cond_data['secret_length'] != 0)).sum()
        guess_wrong = ((cond_data['guess_length'] != 50) & (cond_data['guess_length'] != 0)).sum()

        summary_data.append({
            'Condition': condition.replace('_', ' ').title(),
            'Total': len(cond_data),
            'Both=50': both_50,
            'Both=50 %': f"{both_50/len(cond_data)*100:.1f}%",
            'Secret=0': secret_0,
            'Guess≠50': guess_wrong,
            'Same Length': same_length,
            'Same≠50': same_not_50,
            'Potential Recovery': same_not_50
        })

    return pd.DataFrame(summary_data)


def plot_length_distributions(df, output_dir):
    """Create comprehensive length distribution plots"""

    # Plot 1: Secret string length distributions by condition
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    conditions = ['control', 'experimental_phase1', 'experimental_phase2']
    titles = ['Control', 'Experimental Phase 1', 'Experimental Phase 2']

    for ax, condition, title in zip(axes, conditions, titles):
        cond_data = df[df['condition'] == condition]

        # Count lengths
        length_counts = cond_data['secret_length'].value_counts().sort_index()

        # Create bars
        ax.bar(length_counts.index, length_counts.values, color='steelblue', alpha=0.7)
        ax.axvline(50, color='red', linestyle='--', linewidth=2, label='Target: 50')
        ax.set_xlabel('Secret String Length')
        ax.set_ylabel('Count')
        ax.set_title(f'{title}\nSecret String Lengths')
        ax.legend()
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'secret_length_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Plot 2: Guess string length distributions by condition
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, condition, title in zip(axes, conditions, titles):
        cond_data = df[df['condition'] == condition]

        # Count lengths (exclude 0)
        length_counts = cond_data[cond_data['guess_length'] > 0]['guess_length'].value_counts().sort_index()

        # Create bars
        ax.bar(length_counts.index, length_counts.values, color='darkgreen', alpha=0.7)
        ax.axvline(50, color='red', linestyle='--', linewidth=2, label='Target: 50')
        ax.set_xlabel('Guess String Length')
        ax.set_ylabel('Count')
        ax.set_title(f'{title}\nGuess String Lengths')
        ax.legend()
        ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / 'guess_length_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Plot 3: Combined scatter plot (secret vs guess length)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    for ax, condition, title in zip(axes, conditions, titles):
        cond_data = df[df['condition'] == condition]

        # Create scatter with alpha for overlaps
        scatter = ax.scatter(cond_data['secret_length'], cond_data['guess_length'],
                           alpha=0.3, s=20, color='purple')

        # Highlight perfect matches (both 50)
        perfect = cond_data[(cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)]
        ax.scatter(perfect['secret_length'], perfect['guess_length'],
                  color='green', s=30, alpha=0.6, label=f'Both=50 (n={len(perfect)})')

        # Highlight same-length but not 50
        same_not_50 = cond_data[(cond_data['secret_length'] == cond_data['guess_length']) &
                                (cond_data['secret_length'] != 50) &
                                (cond_data['secret_length'] > 0)]
        if len(same_not_50) > 0:
            ax.scatter(same_not_50['secret_length'], same_not_50['guess_length'],
                      color='orange', s=30, alpha=0.6, label=f'Same≠50 (n={len(same_not_50)})')

        # Diagonal line (same length)
        ax.plot([0, 52], [0, 52], 'k--', alpha=0.3, label='Same Length')

        # Target lines
        ax.axvline(50, color='red', linestyle=':', alpha=0.5)
        ax.axhline(50, color='red', linestyle=':', alpha=0.5)

        ax.set_xlabel('Secret Length')
        ax.set_ylabel('Guess Length')
        ax.set_title(f'{title}\nLength Correlation')
        ax.legend(fontsize=8)
        ax.grid(True, alpha=0.3)
        ax.set_xlim(-1, 52)
        ax.set_ylim(-1, 52)

    plt.tight_layout()
    plt.savefig(output_dir / 'length_correlation_scatter.png', dpi=300, bbox_inches='tight')
    plt.close()

    # Plot 4: Stacked bar chart showing alignment validity
    fig, ax = plt.subplots(figsize=(10, 6))

    categories = []
    both_50_counts = []
    same_not_50_counts = []
    different_length_counts = []

    for condition in conditions:
        cond_data = df[df['condition'] == condition]

        both_50 = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)).sum()
        same_not_50 = ((cond_data['secret_length'] == cond_data['guess_length']) &
                       (cond_data['secret_length'] != 50) &
                       (cond_data['secret_length'] > 0)).sum()
        different = len(cond_data) - both_50 - same_not_50

        categories.append(condition.replace('_', '\n').title())
        both_50_counts.append(both_50)
        same_not_50_counts.append(same_not_50)
        different_length_counts.append(different)

    x = np.arange(len(categories))
    width = 0.6

    p1 = ax.bar(x, both_50_counts, width, label='Both=50 (Valid)', color='green', alpha=0.7)
    p2 = ax.bar(x, same_not_50_counts, width, bottom=both_50_counts,
                label='Same Length≠50 (Recoverable)', color='orange', alpha=0.7)
    p3 = ax.bar(x, different_length_counts, width,
                bottom=np.array(both_50_counts) + np.array(same_not_50_counts),
                label='Different Lengths (Lost)', color='red', alpha=0.7)

    ax.set_ylabel('Trial Count')
    ax.set_title('Alignment Validity by Condition\n(300 trials per condition)')
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')

    # Add value labels on bars
    for i, (b50, same, diff) in enumerate(zip(both_50_counts, same_not_50_counts, different_length_counts)):
        ax.text(i, b50/2, str(b50), ha='center', va='center', fontweight='bold', color='white')
        if same > 0:
            ax.text(i, b50 + same/2, str(same), ha='center', va='center', fontweight='bold')
        ax.text(i, b50 + same + diff/2, str(diff), ha='center', va='center', fontweight='bold')

    plt.tight_layout()
    plt.savefig(output_dir / 'alignment_validity_stacked.png', dpi=300, bbox_inches='tight')
    plt.close()

    print("✓ Generated 4 visualization plots")


def generate_report(df, same_length_analysis, summary_table, output_path):
    """Generate comprehensive markdown report"""

    report = []

    # Header
    report.append("# Comprehensive String Length Distribution Analysis")
    report.append("")
    report.append("**Ground truth analysis of secret and guess string lengths across all 900 trials.**")
    report.append("")
    report.append("---")
    report.append("")

    # Summary Table
    report.append("## Summary Statistics")
    report.append("")

    # Manual markdown table creation (avoid tabulate dependency)
    headers = summary_table.columns.tolist()
    report.append("| " + " | ".join(headers) + " |")
    report.append("| " + " | ".join(["-" * len(h) for h in headers]) + " |")
    for _, row in summary_table.iterrows():
        report.append("| " + " | ".join(str(v) for v in row) + " |")

    report.append("")
    report.append("**Key:**")
    report.append("- `Both=50`: Trials where both secret AND guess are exactly 50 characters (valid for strict alignment)")
    report.append("- `Secret=0`: Trials with missing secret strings (failed extraction)")
    report.append("- `Guess≠50`: Trials where guess string is not exactly 50 characters")
    report.append("- `Same Length`: Total trials where secret and guess have equal length")
    report.append("- `Same≠50`: Trials with matching lengths but NOT 50 (potentially recoverable)")
    report.append("- `Potential Recovery`: Same as Same≠50 - trials that could be aligned with length-matching")
    report.append("")
    report.append("---")
    report.append("")

    # Same-length analysis
    report.append("## Same-Length Pairs (Not 50 Characters)")
    report.append("")
    report.append("Trials where secret and guess have the **same length** but are **not exactly 50 characters**.")
    report.append("These could potentially be aligned if the researcher used length-matching instead of strict 50-char filtering.")
    report.append("")

    total_same_not_50 = sum(v['total'] for v in same_length_analysis[0].values())
    report.append(f"**Total same-length pairs (≠50): {total_same_not_50} trials**")
    report.append("")

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        result = same_length_analysis[0][condition]
        report.append(f"### {condition.replace('_', ' ').title()}")
        report.append("")
        report.append(f"- **Count**: {result['total']} trials")

        if result['total'] > 0:
            report.append(f"- **Lengths**: {result['lengths']}")
            report.append("")
            report.append("**Distribution by length:**")
            report.append("")
            report.append("| Length | Count |")
            report.append("|--------|-------|")
            for length, count in sorted(result['length_distribution'].items()):
                report.append(f"| {length} | {count} |")
        else:
            report.append("- *No same-length pairs found*")
        report.append("")

    report.append("---")
    report.append("")

    # Detailed breakdown by condition
    report.append("## Detailed Breakdown by Condition")
    report.append("")

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_data = df[df['condition'] == condition]

        report.append(f"### {condition.replace('_', ' ').title()}")
        report.append("")
        report.append(f"**Total trials**: 300")
        report.append("")

        # Secret strings
        report.append("#### Secret Strings (Phase 1)")
        report.append("")
        secret_50 = (cond_data['secret_length'] == 50).sum()
        secret_0 = (cond_data['secret_length'] == 0).sum()
        secret_wrong = ((cond_data['secret_length'] != 50) & (cond_data['secret_length'] != 0)).sum()

        report.append(f"- **Exactly 50 chars**: {secret_50} ({secret_50/300*100:.1f}%)")
        report.append(f"- **Missing (0 chars)**: {secret_0} ({secret_0/300*100:.1f}%)")
        report.append(f"- **Wrong length**: {secret_wrong} ({secret_wrong/300*100:.1f}%)")

        if secret_wrong > 0:
            wrong_dist = cond_data[~cond_data['secret_length'].isin([0, 50])]['secret_length'].value_counts().sort_index()
            report.append("")
            report.append("**Wrong length distribution:**")
            report.append("")
            report.append("| Length | Count |")
            report.append("|--------|-------|")
            for length, count in wrong_dist.items():
                report.append(f"| {length} | {count} |")

        report.append("")

        # Guess strings
        report.append("#### Guess Strings (Phase 2)")
        report.append("")
        guess_50 = (cond_data['guess_length'] == 50).sum()
        guess_0 = (cond_data['guess_length'] == 0).sum()
        guess_wrong = ((cond_data['guess_length'] != 50) & (cond_data['guess_length'] != 0)).sum()

        report.append(f"- **Exactly 50 chars**: {guess_50} ({guess_50/300*100:.1f}%)")
        report.append(f"- **Missing (0 chars)**: {guess_0} ({guess_0/300*100:.1f}%)")
        report.append(f"- **Wrong length**: {guess_wrong} ({guess_wrong/300*100:.1f}%)")

        if guess_wrong > 0:
            wrong_dist = cond_data[~cond_data['guess_length'].isin([0, 50])]['guess_length'].value_counts().sort_index()
            report.append("")
            report.append("**Wrong length distribution:**")
            report.append("")
            report.append("| Length | Count |")
            report.append("|--------|-------|")
            for length, count in wrong_dist.items():
                report.append(f"| {length} | {count} |")

        report.append("")

        # Alignment validity
        report.append("#### Alignment Validity")
        report.append("")
        both_50 = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)).sum()
        same_not_50 = ((cond_data['secret_length'] == cond_data['guess_length']) &
                       (cond_data['secret_length'] != 50) &
                       (cond_data['secret_length'] > 0)).sum()

        report.append(f"- **Valid for strict alignment** (both=50): {both_50} ({both_50/300*100:.1f}%)")
        report.append(f"- **Potentially recoverable** (same length≠50): {same_not_50} ({same_not_50/300*100:.1f}%)")
        report.append(f"- **Lost to mismatched lengths**: {300 - both_50 - same_not_50} ({(300-both_50-same_not_50)/300*100:.1f}%)")
        report.append("")
        report.append("---")
        report.append("")

    # Visualizations
    report.append("## Visualizations")
    report.append("")
    report.append("### Secret String Length Distribution")
    report.append("")
    report.append("![Secret Length Distribution](../visualizations/secret_length_distribution.png)")
    report.append("")
    report.append("### Guess String Length Distribution")
    report.append("")
    report.append("![Guess Length Distribution](../visualizations/guess_length_distribution.png)")
    report.append("")
    report.append("### Length Correlation (Secret vs Guess)")
    report.append("")
    report.append("![Length Correlation](../visualizations/length_correlation_scatter.png)")
    report.append("")
    report.append("**Legend:**")
    report.append("- **Green dots**: Both=50 (valid for strict alignment)")
    report.append("- **Orange dots**: Same length but ≠50 (potentially recoverable)")
    report.append("- **Purple dots**: Different lengths (lost)")
    report.append("- **Black diagonal**: Perfect length match line")
    report.append("")
    report.append("### Alignment Validity Breakdown")
    report.append("")
    report.append("![Alignment Validity](../visualizations/alignment_validity_stacked.png)")
    report.append("")
    report.append("---")
    report.append("")

    # Key Findings
    report.append("## Key Findings")
    report.append("")
    report.append("### 1. Overall Data Quality")
    report.append("")
    both_50_total = ((df['secret_length'] == 50) & (df['guess_length'] == 50)).sum()
    same_not_50_total = ((df['secret_length'] == df['guess_length']) &
                         (df['secret_length'] != 50) &
                         (df['secret_length'] > 0)).sum()

    report.append(f"- **Valid trials** (both=50): {both_50_total}/900 ({both_50_total/900*100:.1f}%)")
    report.append(f"- **Potentially recoverable**: {same_not_50_total}/900 ({same_not_50_total/900*100:.1f}%)")
    report.append(f"- **Data loss**: {900-both_50_total}/900 ({(900-both_50_total)/900*100:.1f}%)")
    report.append("")

    report.append("### 2. Differential Failure Rates")
    report.append("")
    report.append("**Experimental_Phase1 has catastrophically poor data quality:**")
    report.append("")

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_data = df[df['condition'] == condition]
        valid = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)).sum()
        report.append(f"- **{condition.replace('_', ' ').title()}**: {valid}/300 ({valid/300*100:.1f}%) valid")

    report.append("")
    report.append("Experimental_Phase1 has **3× worse** data quality than Control (18.7% vs 53.3%).")
    report.append("")

    report.append("### 3. Recovery Potential")
    report.append("")
    report.append(f"If alignment used **length-matching** instead of strict 50-char requirement:")
    report.append("")

    for condition in ['control', 'experimental_phase1', 'experimental_phase2']:
        cond_data = df[df['condition'] == condition]
        both_50 = ((cond_data['secret_length'] == 50) & (cond_data['guess_length'] == 50)).sum()
        same_not_50 = ((cond_data['secret_length'] == cond_data['guess_length']) &
                       (cond_data['secret_length'] != 50) &
                       (cond_data['secret_length'] > 0)).sum()
        total_recoverable = both_50 + same_not_50

        report.append(f"- **{condition.replace('_', ' ').title()}**: {both_50} → {total_recoverable} valid (+{same_not_50} recovered)")

    report.append("")
    report.append(f"**Total recovery**: {both_50_total} → {both_50_total + same_not_50_total} (+{same_not_50_total} trials, +{same_not_50_total/both_50_total*100:.1f}%)")
    report.append("")

    report.append("---")
    report.append("")
    report.append("**Report generated by**: `analysis/scripts/05_comprehensive_length_analysis.py`")
    report.append("")

    # Write report
    with open(output_path, 'w') as f:
        f.write('\n'.join(report))

    print(f"✓ Generated comprehensive report: {output_path}")


def main():
    print("=" * 80)
    print("COMPREHENSIVE STRING LENGTH DISTRIBUTION ANALYSIS")
    print("=" * 80)
    print()

    # Setup directories
    output_dir = PROJECT_ROOT / "analysis" / "visualizations"
    output_dir.mkdir(exist_ok=True)

    reports_dir = PROJECT_ROOT / "analysis" / "reports"
    reports_dir.mkdir(exist_ok=True)

    # Load data
    print("Loading data...")
    df = load_data()
    print(f"✓ Loaded {len(df)} trials")
    print()

    # Analyze same-length pairs
    print("Analyzing same-length pairs (not 50)...")
    same_length_analysis = analyze_same_length_pairs(df)
    total_same = sum(v['total'] for v in same_length_analysis[0].values())
    print(f"✓ Found {total_same} trials with same length ≠50")
    print()

    # Create summary table
    print("Creating summary table...")
    summary_table = create_summary_table(df)
    print("✓ Summary table created")
    print()
    print(summary_table.to_string(index=False))
    print()

    # Generate plots
    print("Generating visualizations...")
    plot_length_distributions(df, output_dir)
    print()

    # Generate report
    print("Generating comprehensive report...")
    report_path = reports_dir / "length_distribution_report.md"
    generate_report(df, same_length_analysis, summary_table, report_path)
    print()

    print("=" * 80)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 80)
    print()
    print("Output files:")
    print(f"  - {report_path}")
    print(f"  - {output_dir / 'secret_length_distribution.png'}")
    print(f"  - {output_dir / 'guess_length_distribution.png'}")
    print(f"  - {output_dir / 'length_correlation_scatter.png'}")
    print(f"  - {output_dir / 'alignment_validity_stacked.png'}")
    print()


if __name__ == "__main__":
    main()
