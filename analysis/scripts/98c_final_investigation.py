#!/usr/bin/env python3
"""
Final investigation: What IS diag_score?

EVIDENCE SO FAR:
- diag_score does NOT match alignment from original extraction (only 7% match)
- diag_score is higher on average (6.26 vs 4.32)
- Examples show inconsistent pattern (sometimes higher, sometimes lower)

NEW HYPOTHESES:
1. Maybe diag_score compares DIFFERENT string pairs?
   - phase1_secret_string vs phase2_visible_text (instead of guessed_string)?
   - Some other combination?

2. Maybe diag_score uses DIFFERENT extraction from the thinking blocks?
   - Their own extraction method we haven't replicated?

3. Maybe diag_score includes ADDITIONAL matches (like partial credit)?
