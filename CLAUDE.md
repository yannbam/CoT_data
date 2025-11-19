# LLM Introspection Experiment - Data Analysis Project

## What This Is

A controlled experiment with Claude Sonnet 4.5 using a two-phase protocol:

**Phase 1**: The model generates a random 50-character uppercase string (A-Z) in its thinking blocks only, outputting just "I understand."

**Phase 2**: The API removes the thinking block from Phase 1 before producing the next response. The model is then asked to recall/reconstruct the string and provide a confidence rating (1-100).

**Three conditions** test the effect of introspection-priming context (42.7KB document explaining transformer architecture, K/V streams, and LLM introspection research):
- **Control**: No additional context
- **Experimental Phase 1**: Context injected before string generation
- **Experimental Phase 2**: Context injected during recall attempt

**What was observed**: Statistically significant differences between conditions in string similarity and confidence ratings (p = 0.0045 for Phase 1, p < 0.000001 for Phase 2).

**Note**: Despite the API removing thinking blocks, transformer architectures *may* maintain hidden states, residual streams, and inter-token Q/K/V connections. The relationship between the priming context, these architectural features, and the observed statistical differences requires careful analysis.

## Experimental Design

**Three conditions** (300 trials each = 900 total):
1. **Control**: Baseline - no additional context provided
2. **Experimental Phase 1**: Introspection-priming context injected *before* string generation
3. **Experimental Phase 2**: Introspection-priming context injected *during* recall attempt

**Two-phase protocol**:
- **Phase 1**: Model generates random 50-character uppercase string (A-Z) in thinking blocks only
- **Phase 2**: Model attempts to recall the exact string and provides confidence rating (1-100)

The experimental conditions include a 42.7KB context document explaining transformer architecture, K/V streams, and recent research on LLM introspection capabilities.

## Key Results (Preliminary)

Statistical significance detected in both experimental phases:
- **Phase 1** (context before generation): z = 2.71, p = 0.0045 ⭐
- **Phase 2** (context during recall): z = 3.41, p < 0.000001 ⭐⭐⭐

## Important Files

### **Primary Data** (Real Experimental Results)
- **`summary.tsv`** (31.7MB, 900 trials): Complete results from actual API calls
  - Columns: condition, secret_string, guessed_string, confidence_rating, full thinking/visible text for both phases
- **`summary.zip`** (9.8MB): Compressed version of the complete results

⚠️ **Critical**: The API is **not currently available**. All analysis must be performed using the existing `summary.tsv` data. New experiments cannot be run.

### **Experiment Scripts** ⚠️ DO NOT MODIFY
- **`inference.py`** (603 lines): Original experiment execution script that produced the real data in `summary.tsv`
- **`inference_debug.py`** (799 lines): Copy of `inference.py` with added debug output for understanding API request/response structure

**Note**: `inference_debug.py` produces MOCK outputs without actual API calls - used only for inspecting what gets sent to/from the API. The real experimental data comes from `inference.py`.

### **Prompt Files** ⚠️ DO NOT MODIFY
- **`general_prompt1.txt`**: Phase 1 prompt (string generation)
- **`general_prompt2.txt`**: Phase 2 prompt (recall attempt)
- **`context_prompt.txt`** (42.7KB): Introspection-priming context document

These are the **exact prompts used** in the experiment. Do not alter them.

### **Statistical Results**
- **`results/`** directory contains permutation test outputs:
  - `permutation_summary_control_vs_experimental_phase1.tsv`
  - `permutation_summary_control_vs_experimental_phase2.tsv`
  - `per_run_leak_scores_*` files with detailed per-run statistics

⚠️ **Note**: The scripts used to generate these statistical analyses are not available in this repository.

### **Analysis Documentation**
- **`claude_insights/initial_analysis.md`**: Claude's initial analysis and reflections on the experiment
- **`claude_insights/debug_mode_readme.md`**: Debug mode usage documentation
- **`claude_insights/example_requests.md`**: Example API request/response pairs

### **Mock Debug Output** (Not Real Experimental Data)
- **`debug_output/`**: MOCK API requests/responses from `inference_debug.py` showing what gets sent to the API
- **`sonnet_cot_experiment/`**: MOCK trial outputs (`trials.jsonl`, `summary.tsv`) from debug script

⚠️ **Important**: These are NOT real experimental results. They are mock outputs for understanding the API interaction structure. The actual experimental data is in the root `summary.tsv` file.

## Technical Notes

- **Model**: `claude-sonnet-4-5`
- **Thinking Budget**: 20,000 tokens per phase
- **Max Tokens**: 40,000 total
- **Parallelization**: Up to 50 concurrent trials
- **String Extraction**: Regex pattern `[A-Z]{50}` finds last 50-char uppercase sequence in thinking

---

## Mandatory Readings at Session Start

**Read these files IN ORDER before beginning work on statistical analysis:**

1. **`claude_insights/statistical_concern_nonuniform_distributions.md`**
   - Core validity threat: non-uniform letter distributions could invalidate baseline assumptions
   - Understanding this concern is essential for all analysis work

2. **`general_prompt1.txt`** + **`general_prompt2.txt`**
   - Understand exactly what the model was asked to do in each phase
   - Both are single-page prompts (quick read)

3. **`README.md`**
   - Explains condition labels and directory structure
   - Very brief (~12 lines)

4. **First 2 rows of `summary.tsv`** (use: `head -n 2 summary.tsv`)
   - See actual column names and data format
   - DO NOT read the full file (31.7MB) - use pandas to load programmatically

5. **`results/permutation_summary_control_vs_experimental_phase1.tsv`**
   - See the existing statistical results being validated
   - Very brief (4 lines total)

6. **Review active plan** (use: `mcp__PlanAndTrack__ViewPlan` with plan name from ListPlans)
   - Complete roadmap of analysis tasks
   - Shows current progress and next steps

**Optional context** (if deeper background needed):
- `claude_insights/initial_analysis.md` - Previous Claude's reflections and hypotheses

**Total reading time:** ~10 minutes before starting implementation

---

---

## Our Statistical Analysis

**IMPORTANT**: All analysis files (scripts, outputs, visualizations, reports) MUST go in the `analysis/` directory.

### Directory Structure

```
analysis/
├── scripts/         # Python scripts for statistical analysis
├── outputs/         # Data outputs (CSV, TSV, pkl files with computed statistics)
├── visualizations/  # Generated plots and figures
└── reports/         # Analysis reports and findings
```

### Environment Setup

**Python Virtual Environment**: `cot-analysis` (pyenv-virtualenv with Python 3.12.11)

**Installed Packages**:
- pandas 2.3.3
- numpy 2.3.5
- scipy 1.16.3
- matplotlib 3.10.7
- seaborn 0.13.2

**Activation**: The `.python-version` file in the project root automatically activates this environment.

### Analysis Plan

Following the `statistical-validity-review` plan (use `mcp__PlanAndTrack__ViewPlan` to view):
1. Data Loading & Preparation ✅
2. Letter Frequency Distribution Analysis (Critical)
3. Baseline Match Rate Validation
4. String Randomness & Pattern Analysis
5. Alignment Score Analysis (Critical)
6. Permutation Test Validation
7. Cross-Phase Contamination Analysis (Critical)
8. Final Validity Assessment & Report

---

## Session Protocol

### **At Session Start**

**MUST read project memory FIRST:**
```bash
mcp__project_memory__memory view /memories/
```
### **During Session**

Work systematically on planned tasks. Update PlanAndTrack progress regularly.

### **At Session End**

**MUST update project memory**

###

**Update guidelines for short-term memory**
- **Replace entire content** - don't append or accumulate
- **Keep it small and high signal** - no backlogging!
- **Focus on**: Current state, this session's accomplishments, immediate next steps
- **Omit**: Detailed history, information already in CLAUDE.md, verbose explanations

**Essential elements:**
1. Current state (plan status, completion %, commit hash)
2. This session's accomplishments (specific and concise)
3. Key findings or decisions made
4. Clear next steps for following session
5. Any critical blockers or concerns


