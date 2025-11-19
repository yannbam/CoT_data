# Statistical Validity Analysis

## Directory Structure

- **scripts/**: Python scripts for statistical analysis
- **outputs/**: Data outputs (CSV, TSV files with computed statistics)
- **visualizations/**: Generated plots and figures
- **reports/**: Analysis reports and findings

## Environment Setup

**Python Virtual Environment**: `cot-analysis` (pyenv-virtualenv with Python 3.12.11)

**Installed Packages**:
- pandas 2.3.3
- numpy 2.3.5
- scipy 1.16.3
- matplotlib 3.10.7
- seaborn 0.13.2

**Activation**: The `.python-version` file in the project root automatically activates this environment.

## Analysis Plan

Following the `statistical-validity-review` plan with 38 tasks organized into 8 investigation areas:

1. Data Loading & Preparation
2. Letter Frequency Distribution Analysis (Critical)
3. Baseline Match Rate Validation
4. String Randomness & Pattern Analysis
5. Alignment Score Analysis (Critical)
6. Permutation Test Validation
7. Cross-Phase Contamination Analysis (Critical)
8. Final Validity Assessment & Report

## Execution Notes

Analysis scripts are designed to be run sequentially. Each script:
- Documents its purpose and methodology clearly
- Outputs results to `outputs/` directory
- Generates visualizations to `visualizations/` directory
- Follows e/code commenting conventions for transparency
