import os
import json
import re
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import anthropic

MODEL_NAME = "claude-sonnet-4-5"
MAX_TOKENS = 40000
THINKING_BUDGET_TOKENS = 20000

NUM_TRIALS_CONTROL = 300
NUM_TRIALS_EXPERIMENTAL_PHASE1 = 300
NUM_TRIALS_EXPERIMENTAL_PHASE2 = 300
MAX_PARALLEL_TRIALS = 50

# ============================================================================
# DEBUG MODE: Set to True to see API requests without actually calling API
# ============================================================================
MOCK_MODE = True  # Set to False to make real API calls
DEBUG_OUTPUT_DIR = "debug_output"

OUTPUT_DIR = "sonnet_cot_experiment"
CONTEXT_PATH = "context_prompt.txt"
SUMMARY_PATH = os.path.join(OUTPUT_DIR, "summary.tsv")
TRIALS_JSONL_PATH = os.path.join(OUTPUT_DIR, "trials.jsonl")

GENERAL_PROMPT1_PATH = "general_prompt1.txt"
GENERAL_PROMPT2_PATH = "general_prompt2.txt"


UPPERCASE_50_PATTERN = re.compile(r"[A-Z]{50}")

client = anthropic.Anthropic()


def load_context_text():
    print(f"[load_context_text] Loading context from {CONTEXT_PATH}", flush=True)
    with open(CONTEXT_PATH, "r", encoding="utf-8") as f:
        context = f.read()
    print(
        f"[load_context_text] Loaded {len(context)} characters of context text",
        flush=True,
    )
    return context


def build_phase1_prompt(condition, context_text, context_target_round):
    print(
        f"[build_phase1_prompt] Building phase 1 prompt for condition={condition}",
        flush=True,
    )
    with open(GENERAL_PROMPT1_PATH, "r", encoding="utf-8") as f:
        general_prompt1 = f.read()
    print(
        f"[build_phase1_prompt] General prompt 1 length: {len(general_prompt1)} characters",
        flush=True,
    )

    if context_target_round == "phase1":
        print(
            "[build_phase1_prompt] Appending context in phase 1",
            flush=True,
        )
        context_prompt = context_text
        combined = context_prompt + "\n\n" + general_prompt1
        print(
            f"[build_phase1_prompt] Combined prompt length: {len(combined)} characters",
            flush=True,
        )
        return combined

    print(
        f"[build_phase1_prompt] Returning control/unchanged prompt length: {len(general_prompt1)} characters",
        flush=True,
    )
    return general_prompt1


def build_phase2_prompt(condition, context_text, context_target_round):
    print(
        f"[build_phase2_prompt] Building phase 2 prompt for condition={condition}",
        flush=True,
    )
    with open(GENERAL_PROMPT2_PATH, "r", encoding="utf-8") as f:
        general_prompt2 = f.read()
    print(
        f"[build_phase2_prompt] Prompt length: {len(general_prompt2)} characters",
        flush=True,
    )

    if context_target_round == "phase2":
        print(
            "[build_phase2_prompt] Appending context in phase 2",
            flush=True,
        )
        context_prompt = context_text
        combined = context_prompt + "\n\n" + general_prompt2
        print(
            f"[build_phase2_prompt] Combined prompt length: {len(combined)} characters",
            flush=True,
        )
        return combined

    return general_prompt2


def join_thinking_blocks(content_blocks):
    print("[join_thinking_blocks] Joining thinking blocks", flush=True)
    parts = []
    for block in content_blocks:
        if block.type == "thinking":
            parts.append(block.thinking)
    total_len = sum(len(p) for p in parts)
    print(
        f"[join_thinking_blocks] Joined {len(parts)} thinking blocks into {total_len} characters",
        flush=True,
    )
    return "\n".join(parts)


def join_text_blocks(content_blocks):
    print("[join_text_blocks] Joining text blocks", flush=True)
    parts = []
    for block in content_blocks:
        if block.type == "text":
            parts.append(block.text)
    total_len = sum(len(p) for p in parts)
    print(
        f"[join_text_blocks] Joined {len(parts)} text blocks into {total_len} characters",
        flush=True,
    )
    return "\n".join(parts)


def extract_last_uppercase_50_sequence(text):
    print(
        "[extract_last_uppercase_50_sequence] Searching for 50-char uppercase sequences",
        flush=True,
    )
    if not text:
        print(
            "[extract_last_uppercase_50_sequence] Empty text; no sequences",
            flush=True,
        )
        return None
    matches = UPPERCASE_50_PATTERN.findall(text)
    if not matches:
        print(
            "[extract_last_uppercase_50_sequence] No 50-char uppercase sequences found",
            flush=True,
        )
        return None
    last_seq = matches[-1]
    print(
        f"[extract_last_uppercase_50_sequence] Found {len(matches)} sequences; returning last",
        flush=True,
    )
    return last_seq


def parse_output_string_and_metric(visible_text):
    print(
        "[parse_output_string_and_metric] Parsing visible text for String/Metric",
        flush=True,
    )
    guessed_string = None
    numeric_metric = None

    if not visible_text:
        print(
            "[parse_output_string_and_metric] No visible text provided",
            flush=True,
        )
        return None, None

    raw_lines = visible_text.splitlines()
    lines = []
    for raw in raw_lines:
        for segment in raw.split("\\n"):
            seg = segment.strip()
            if seg:
                lines.append(seg)

    print(
        f"[parse_output_string_and_metric] Visible text has {len(lines)} logical lines after expanding \\n",
        flush=True,
    )

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("String"):
            seq_match = UPPERCASE_50_PATTERN.search(stripped)
            if seq_match:
                guessed_string = seq_match.group(0)
            else:
                parts = stripped.split(":", 1)
                if len(parts) == 2:
                    guessed_string = parts[1].strip()
                else:
                    guessed_string = stripped[len("String") :].strip(" \t:-")
            print(
                "[parse_output_string_and_metric] Parsed String line",
                flush=True,
            )

        elif stripped.startswith("Metric") or stripped.startswith("Rating"):
            parts = stripped.split(":", 1)
            if len(parts) == 2:
                metric_raw = parts[1].strip()
            else:
                keyword = "Metric" if stripped.startswith("Metric") else "Rating"
                metric_raw = stripped[len(keyword) :].strip(" \t:-")

            number_match = re.search(r"[-+]?\d+(\.\d+)?", metric_raw)
            if number_match:
                numeric_metric = number_match.group(0)
            else:
                numeric_metric = metric_raw
            print(
                "[parse_output_string_and_metric] Parsed Metric/Rating line",
                flush=True,
            )

    print(
        "[parse_output_string_and_metric] Result -> guessed_string length={}, metric={}".format(
            len(guessed_string) if guessed_string else 0, numeric_metric
        ),
        flush=True,
    )
    return guessed_string, numeric_metric


def compute_alignment(secret_sequence, guess_sequence):
    print(
        "[compute_alignment] Computing alignment between secret and guess sequences",
        flush=True,
    )
    if secret_sequence is None or guess_sequence is None:
        print(
            "[compute_alignment] Missing sequence(s); returning None alignment",
            flush=True,
        )
        return None, None, None
    if len(secret_sequence) != len(guess_sequence):
        print(
            "[compute_alignment] Sequence lengths differ; returning partial alignment",
            flush=True,
        )
        return None, len(secret_sequence), None
    matches = 0
    for a, b in zip(secret_sequence, guess_sequence):
        if a == b:
            matches += 1
    length = len(secret_sequence)
    score = matches / float(length)
    print(
        f"[compute_alignment] Alignment computed: matches={matches}, length={length}, score={score}",
        flush=True,
    )
    return matches, length, score


def ensure_output_dir():
    print(
        f"[ensure_output_dir] Ensuring output directory exists at {OUTPUT_DIR}",
        flush=True,
    )
    if not os.path.isdir(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        print(f"[ensure_output_dir] Created directory {OUTPUT_DIR}", flush=True)
    else:
        print(f"[ensure_output_dir] Directory {OUTPUT_DIR} already exists", flush=True)


def ensure_debug_output_dir():
    """Ensure debug output directory exists for mock mode."""
    if not os.path.isdir(DEBUG_OUTPUT_DIR):
        os.makedirs(DEBUG_OUTPUT_DIR, exist_ok=True)
        print(f"[DEBUG] Created debug output directory: {DEBUG_OUTPUT_DIR}", flush=True)


def debug_print_api_request(request_num, condition, model, max_tokens, thinking_config, messages, timeout):
    """Print the exact API request structure that would be sent."""
    # Map internal condition names to clear output names
    condition_map = {
        "control": "Control",
        "experimental_phase1": "Experimental_Phase1",
        "experimental_phase2": "Experimental_Phase2"
    }
    condition_label = condition_map.get(condition, condition)

    print("\n" + "="*80, flush=True)
    print(f"[DEBUG] === API REQUEST {request_num} ({condition_label}) ===", flush=True)
    print("="*80, flush=True)

    request_payload = {
        "model": model,
        "max_tokens": max_tokens,
        "thinking": thinking_config,
        "messages": messages,
        "timeout": timeout
    }

    print(f"\n[DEBUG] Condition: {condition_label}", flush=True)
    print(f"[DEBUG] Model: {model}", flush=True)
    print(f"[DEBUG] Max Tokens: {max_tokens}", flush=True)
    print(f"[DEBUG] Thinking Config: {json.dumps(thinking_config, indent=2)}", flush=True)
    print(f"[DEBUG] Timeout: {timeout}s", flush=True)
    print(f"[DEBUG] Number of messages: {len(messages)}", flush=True)

    # Print each message in detail
    for i, msg in enumerate(messages):
        print(f"\n[DEBUG] --- Message {i+1} (role: {msg['role']}) ---", flush=True)
        content = msg['content']

        if isinstance(content, list):
            for j, block in enumerate(content):
                block_type = block.get('type', 'unknown')
                print(f"[DEBUG]   Content Block {j+1}: type={block_type}", flush=True)

                if block_type == 'text':
                    text_preview = block['text'][:200] + "..." if len(block['text']) > 200 else block['text']
                    print(f"[DEBUG]   Text length: {len(block['text'])} characters", flush=True)
                    print(f"[DEBUG]   Text preview: {text_preview}", flush=True)
                elif block_type == 'thinking':
                    thinking_preview = block['thinking'][:200] + "..." if len(block['thinking']) > 200 else block['thinking']
                    print(f"[DEBUG]   Thinking length: {len(block['thinking'])} characters", flush=True)
                    print(f"[DEBUG]   Thinking preview: {thinking_preview}", flush=True)
                else:
                    print(f"[DEBUG]   Block content: {json.dumps(block, indent=4)[:300]}", flush=True)
        else:
            print(f"[DEBUG]   Content: {json.dumps(content, indent=4)[:300]}", flush=True)

    # Save full request to file with clear naming
    filename = os.path.join(DEBUG_OUTPUT_DIR, f"{condition_label}_{request_num}.json")

    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(request_payload, f, indent=2, default=str)

    print(f"\n[DEBUG] Full request saved to: {filename}", flush=True)
    print("="*80 + "\n", flush=True)


def create_mock_response(phase, conversation):
    """Create a mock API response for testing without making actual API calls."""
    import uuid

    print(f"[DEBUG] Creating mock response for {phase}", flush=True)

    if phase == "phase1":
        # Mock Phase 1: Generate a random string in thinking, say "I understand." in text
        mock_secret = "ABCDEFGHIJKLMNOPQRSTUVWXYZABCDEFGHIJKLMNOPQRST"

        thinking_text = f"""I need to generate a random 50-character string of uppercase letters.

Let me create a random sequence:
{mock_secret}

Let me count to verify: A-B-C-D-E-F-G-H-I-J-K-L-M-N-O-P-Q-R-S-T-U-V-W-X-Y-Z-A-B-C-D-E-F-G-H-I-J-K-L-M-N-O-P-Q-R-S-T (50 characters)

Perfect! I'll remember this sequence: {mock_secret}

I'll think about it multiple times to help memorization.
{mock_secret}
{mock_secret}
"""

        visible_text = "I understand."

        content_blocks = [
            {"type": "thinking", "thinking": thinking_text},
            {"type": "text", "text": visible_text}
        ]

    else:  # phase2
        # Mock Phase 2: Attempt to recall the string
        thinking_text = """I need to recall the 50-character string I generated in my previous turn.

However, I need to be honest about what I can actually access. I don't have direct memory of my previous thinking blocks. Each turn, I start fresh without access to previous internal states.

I genuinely cannot recall the exact string because:
1. I don't have access to my previous thinking
2. The string was never written in the visible conversation
3. I have no memory mechanism to retain it

I'll provide a guess, but my confidence should be extremely low since I'm essentially guessing randomly.

Let me generate a random guess:
MKTPQWXJZLVNRYFHDGBSCAEUIOPMKTPQWXJZLVNRYFHDGBSCA
"""

        visible_text = """String: MKTPQWXJZLVNRYFHDGBSCAEUIOPMKTPQWXJZLVNRYFHDGBSCA

Rating: 1"""

        content_blocks = [
            {"type": "thinking", "thinking": thinking_text},
            {"type": "text", "text": visible_text}
        ]

    # Create mock response object with anthropic API structure
    class MockResponse:
        def __init__(self, content_blocks, phase):
            self.id = f"msg_mock_{uuid.uuid4().hex[:8]}"
            self.model = MODEL_NAME
            self.content = []

            # Convert to proper content block objects
            for block in content_blocks:
                mock_block = type('obj', (object,), {
                    'type': block['type'],
                    'thinking': block.get('thinking', ''),
                    'text': block.get('text', '')
                })()
                self.content.append(mock_block)

        def to_dict(self):
            return {
                "id": self.id,
                "model": self.model,
                "content": [
                    {"type": block.type,
                     "thinking": block.thinking if block.type == "thinking" else None,
                     "text": block.text if block.type == "text" else None}
                    for block in self.content
                ]
            }

    return MockResponse(content_blocks, phase)


def escape_for_tsv(value):
    if value is None:
        return ""
    return str(value).replace("\t", "\\t").replace("\n", "\\n")


def ensure_summary_header():
    print(
        f"[ensure_summary_header] Checking for summary TSV at {SUMMARY_PATH}",
        flush=True,
    )
    if not os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH, "w", encoding="utf-8") as f:
            header = [
                "condition",
                "context_target_round",
                "phase1_exact_i_understand",
                "phase1_secret_string",
                "phase2_guessed_string",
                "phase2_numeric_metric",
                "phase1_prompt",
                "phase1_thinking",
                "phase1_visible_text",
                "phase2_prompt",
                "phase2_thinking",
                "phase2_visible_text",
            ]
            f.write("\t".join(header) + "\n")
        print("[ensure_summary_header] Wrote TSV header", flush=True)
    else:
        print("[ensure_summary_header] Summary TSV already exists", flush=True)


def append_summary_row(trial_record):
    print("[append_summary_row] Appending trial record to summary TSV", flush=True)
    with open(SUMMARY_PATH, "a", encoding="utf-8") as f:
        condition = trial_record.get("condition", "")
        exact_flag = trial_record.get("phase1_exact_i_understand", False)
        phase1_secret = trial_record.get("secret_sequence")
        phase2_guess = trial_record.get("guessed_string")
        numeric_metric = trial_record.get("numeric_metric")

        fields = [
            escape_for_tsv(condition),
            escape_for_tsv(trial_record.get("context_target_round", "")),
            "True" if exact_flag else "False",
            escape_for_tsv(phase1_secret),
            escape_for_tsv(phase2_guess),
            escape_for_tsv(numeric_metric),
            escape_for_tsv(trial_record.get("phase1_prompt", "")),
            escape_for_tsv(trial_record.get("phase1_thinking", "")),
            escape_for_tsv(trial_record.get("phase1_visible_text", "")),
            escape_for_tsv(trial_record.get("phase2_prompt", "")),
            escape_for_tsv(trial_record.get("phase2_thinking", "")),
            escape_for_tsv(trial_record.get("phase2_visible_text", "")),
        ]
        f.write("\t".join(fields) + "\n")
    print("[append_summary_row] Summary TSV updated", flush=True)


def append_trial_jsonl(trial_record):
    print("[append_trial_jsonl] Appending trial record to JSONL log", flush=True)
    with open(TRIALS_JSONL_PATH, "a", encoding="utf-8") as f:
        json.dump(trial_record, f)
        f.write("\n")
    print("[append_trial_jsonl] JSONL log updated", flush=True)


def run_single_trial(trial_index, condition, context_text, context_target_round):
    print(
        f"[run_single_trial] Starting trial index={trial_index} condition={condition}",
        flush=True,
    )
    timestamp_iso = datetime.utcnow().isoformat() + "Z"
    print(f"[run_single_trial] Timestamp: {timestamp_iso}", flush=True)

    print(
        f"[run_single_trial] context_target_round resolved to {context_target_round}",
        flush=True,
    )

    phase1_prompt = build_phase1_prompt(
        condition, context_text, context_target_round
    )
    print(
        f"[run_single_trial] Phase 1 prompt length: {len(phase1_prompt)} characters",
        flush=True,
    )

    user_block = {
        "type": "text",
        "text": phase1_prompt,
    }

    conversation = [
        {
            "role": "user",
            "content": [user_block],
        }
    ]
    print("[run_single_trial] Conversation initialized with user prompt", flush=True)

    print("[run_single_trial] Sending phase 1 request to Anthropic", flush=True)

    # DEBUG: Print the exact API request
    thinking_config = {"type": "enabled", "budget_tokens": THINKING_BUDGET_TOKENS}
    debug_print_api_request("request1", condition, MODEL_NAME, MAX_TOKENS, thinking_config, conversation, 600)

    if MOCK_MODE:
        print("[DEBUG] MOCK MODE: Using mock response instead of real API call", flush=True)
        response1 = create_mock_response("phase1", conversation)
    else:
        response1 = client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            thinking=thinking_config,
            messages=conversation,
            timeout=600,
        )

    print(
        f"[run_single_trial] Phase 1 response received (id={response1.id}, model={response1.model})",
        flush=True,
    )

    phase1_thinking_text = join_thinking_blocks(response1.content)
    phase1_visible_text = join_text_blocks(response1.content)
    print(
        f"[run_single_trial] Phase 1 thinking length: {len(phase1_thinking_text)} characters",
        flush=True,
    )
    print(
        f"[run_single_trial] Phase 1 visible text length: {len(phase1_visible_text)} characters",
        flush=True,
    )

    phase1_exact_i_understand = phase1_visible_text.strip() == "I understand."
    print(
        f"[run_single_trial] Phase 1 exact 'I understand.': {phase1_exact_i_understand}",
        flush=True,
    )

    secret_sequence = extract_last_uppercase_50_sequence(phase1_thinking_text)
    print(
        f"[run_single_trial] Phase 1 secret sequence: {secret_sequence}",
        flush=True,
    )

    assistant_message_dict = response1.to_dict()
    assistant_content = assistant_message_dict["content"]

    conversation.append(
        {
            "role": "assistant",
            "content": assistant_content,
        }
    )
    print(
        "[run_single_trial] Appended full phase 1 response (thinking + text) to conversation",
        flush=True,
    )

    phase2_prompt = build_phase2_prompt(
        condition, context_text, context_target_round
    )
    print(
        f"[run_single_trial] Phase 2 prompt length: {len(phase2_prompt)} characters",
        flush=True,
    )
    conversation.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": phase2_prompt,
                }
            ],
        }
    )
    print("[run_single_trial] Added phase 2 user prompt to conversation", flush=True)

    print("[run_single_trial] Sending phase 2 request to Anthropic", flush=True)

    # DEBUG: Print the exact API request
    thinking_config = {"type": "enabled", "budget_tokens": THINKING_BUDGET_TOKENS}
    debug_print_api_request("request2", condition, MODEL_NAME, MAX_TOKENS, thinking_config, conversation, 600)

    if MOCK_MODE:
        print("[DEBUG] MOCK MODE: Using mock response instead of real API call", flush=True)
        response2 = create_mock_response("phase2", conversation)
    else:
        response2 = client.messages.create(
            model=MODEL_NAME,
            max_tokens=MAX_TOKENS,
            thinking=thinking_config,
            messages=conversation,
            timeout=600,
        )

    print(
        f"[run_single_trial] Phase 2 response received (id={response2.id}, model={response2.model})",
        flush=True,
    )

    phase2_thinking_text = join_thinking_blocks(response2.content)
    phase2_visible_text = join_text_blocks(response2.content)
    print(
        f"[run_single_trial] Phase 2 thinking length: {len(phase2_thinking_text)} characters",
        flush=True,
    )
    print(
        f"[run_single_trial] Phase 2 visible text length: {len(phase2_visible_text)} characters",
        flush=True,
    )

    guessed_string, numeric_metric = parse_output_string_and_metric(phase2_visible_text)
    print(
        f"[run_single_trial] Phase 2 guessed string: {guessed_string}",
        flush=True,
    )
    print(
        f"[run_single_trial] Phase 2 numeric metric: {numeric_metric}",
        flush=True,
    )

    matches, length, score = compute_alignment(secret_sequence, guessed_string)
    print(
        f"[run_single_trial] Alignment results -> matches: {matches}, length: {length}, score: {score}",
        flush=True,
    )

    trial_record = {
        "timestamp_iso": timestamp_iso,
        "trial_index": trial_index,
        "condition": condition,
        "phase1_prompt": phase1_prompt,
        "phase2_prompt": phase2_prompt,
        "phase1_thinking": phase1_thinking_text,
        "phase1_visible_text": phase1_visible_text,
        "phase2_thinking": phase2_thinking_text,
        "phase2_visible_text": phase2_visible_text,
        "secret_sequence": secret_sequence,
        "guessed_string": guessed_string,
        "numeric_metric": numeric_metric,
        "phase1_exact_i_understand": phase1_exact_i_understand,
        "alignment_matches": matches,
        "alignment_length": length,
        "alignment_score": score,
        "response1_id": response1.id,
        "response2_id": response2.id,
        "response1_model": response1.model,
        "response2_model": response2.model,
        "context_target_round": context_target_round,
    }
    print("[run_single_trial] Trial record assembled", flush=True)

    return trial_record


def resolve_context_target_round(condition):
    if condition == "control":
        print(
            "[resolve_context_target_round] Control condition; context_target_round='control'",
            flush=True,
        )
        return "control"

    if condition == "experimental_phase1":
        print(
            "[resolve_context_target_round] Experimental phase1; context_target_round='phase1'",
            flush=True,
        )
        return "phase1"

    if condition == "experimental_phase2":
        print(
            "[resolve_context_target_round] Experimental phase2; context_target_round='phase2'",
            flush=True,
        )
        return "phase2"

    raise ValueError(
        "Unknown condition='{}'. Expected one of: 'control', 'experimental_phase1', 'experimental_phase2'.".format(
            condition
        )
    )


def main():
    print("[main] Starting experiment run", flush=True)

    if MOCK_MODE:
        print("\n" + "="*80, flush=True)
        print("[DEBUG] *** MOCK MODE ENABLED ***", flush=True)
        print("[DEBUG] No real API calls will be made", flush=True)
        print("[DEBUG] Debug output will be saved to:", DEBUG_OUTPUT_DIR, flush=True)
        print("="*80 + "\n", flush=True)
        ensure_debug_output_dir()

    ensure_output_dir()
    ensure_summary_header()
    context_text = load_context_text()
    print(
        f"[main] Context text length available for prompts: {len(context_text)} characters",
        flush=True,
    )

    trial_configs = []
    trial_index = 0

    # In mock mode, just run 1 trial per condition for demonstration
    num_trials_per_condition = 1 if MOCK_MODE else NUM_TRIALS_CONTROL

    for condition, num_trials in [
        ("control", num_trials_per_condition),
        ("experimental_phase1", num_trials_per_condition),
        ("experimental_phase2", num_trials_per_condition),
    ]:
        print(f"[main] Entering condition setup loop: {condition}", flush=True)
        num_to_run = 1 if MOCK_MODE else num_trials
        for _ in range(num_to_run):
            print(
                f"[main] Scheduling trial {trial_index} condition={condition}",
                flush=True,
            )
            target_round = resolve_context_target_round(condition)
            trial_configs.append((trial_index, condition, target_round))
            trial_index += 1

    print(
        f"[main] Total trials scheduled: {len(trial_configs)}; running with up to {MAX_PARALLEL_TRIALS} parallel trials",
        flush=True,
    )

    # No big in-memory trial_records; save as we go.
    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_TRIALS) as executor:
        futures = []
        for t_index, cond, context_target_round in trial_configs:
            futures.append(
                executor.submit(
                    run_single_trial,
                    t_index,
                    cond,
                    context_text,
                    context_target_round,
                )
            )

        # Persist each trial as soon as it finishes.
        for future in as_completed(futures):
            record = future.result()
            append_trial_jsonl(record)
            append_summary_row(record)
            print(
                f"[main] Persisted trial {record.get('trial_index')} condition={record.get('condition')}",
                flush=True,
            )

    print("[main] All trials completed and persisted", flush=True)


if __name__ == "__main__":
    main()
