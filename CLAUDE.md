# LLM Introspection Experiment - Data Analysis Project

## What This Is

A controlled experiment testing whether large language models (Claude Sonnet 4.5) can genuinely introspect - that is, whether they can recall information that existed only in their internal "thinking blocks" from a previous conversation turn.

**Core Question**: Do LLMs have real access to previous internal states, or are claims about introspection just sophisticated confabulation?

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

### **Primary Data**
- **`summary.tsv`** (31.7MB, 900 trials): Complete results with all metrics
  - Columns: condition, secret_string, guessed_string, confidence_rating, full thinking/visible text for both phases
- **`sonnet_cot_experiment/trials.jsonl`**: Raw trial data in JSONL format
- **`sonnet_cot_experiment/summary.tsv`**: Alternative summary format

### **Experiment Scripts** ⚠️ DO NOT MODIFY
- **`inference.py`**: Original experiment execution script (603 lines)
- **`inference_debug.py`**: Debug version with enhanced logging (799 lines)

These are the **original scripts that produced the data**. Modifying them would compromise reproducibility.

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

### **Debug Output**
- **`debug_output/`**: Sample API requests for each condition showing exact prompt structure

## Your Role

You are analyzing this experimental data with **statistical rigor and scientific precision**. See `STATISTICAL_SYSTEM_PROMPT.md` for your operational guidelines.

### Analysis Focus Areas

1. **Alignment Scores**: Character-by-character match quality across conditions
2. **Confidence Calibration**: Are higher confidence ratings justified by performance?
3. **Phase Comparison**: Why does Phase 2 show stronger effects than Phase 1?
4. **Partial Recall Patterns**: Evidence of genuine partial memory vs. pure guessing
5. **Thinking Block Analysis**: Reasoning strategies during recall attempts

## Technical Notes

- **Model**: `claude-sonnet-4-5`
- **Thinking Budget**: 20,000 tokens per phase
- **Max Tokens**: 40,000 total
- **Parallelization**: Up to 50 concurrent trials
- **String Extraction**: Regex pattern `[A-Z]{50}` finds last 50-char uppercase sequence in thinking

## Git Repository State

Several result files were moved from root to `results/` directory:
- `per_run_leak_scores_*.tsv`
- `permutation_summary_*.tsv`

Check `git status` for current state. Original experiment files are committed and should remain unchanged.

---

*This experiment touches on fundamental questions about LLM capabilities, consciousness research, and AI transparency. Approach with scientific rigor, transparent uncertainty communication, and intellectual honesty.*
