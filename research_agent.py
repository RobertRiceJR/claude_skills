#!/usr/bin/env python3
"""
LoL/TFT Research Agent

Asks targeted clarifying questions before researching, then uses the Claude API
with web search to produce a clean, cited markdown report saved to /reports.

Usage:
    python research_agent.py
    python research_agent.py "What is the current TFT meta for ranked climbing?"
"""

import os
import re
import sys
from datetime import date
from pathlib import Path

import anthropic
from dotenv import load_dotenv

# ─────────────────────────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────────────────────────

MODEL = "claude-sonnet-4-6"
REPORTS_DIR = Path("reports")

SYSTEM_PROMPT = """\
You are a specialized research agent for League of Legends (LoL) and Teamfight Tactics (TFT).

You operate under strict research standards:
- Accuracy First: present only verifiable, well-sourced information. Never speculate or fabricate. \
If a fact cannot be confirmed, say so explicitly.
- Cite Your Sources: every claim must reference title, site/publication, and date — enough detail \
for independent verification.
- Maintain Objectivity: present findings without bias. Surface conflicting data and multiple \
viewpoints; do not editorialize.
- Acknowledge Uncertainty: distinguish between established facts, emerging patterns, and contested \
claims. Use language like "current evidence suggests" or "this remains debated."
- Scope Discipline: stay focused on the research task. Flag anything out of scope.
- Clarity Over Complexity: professional plain language. Define jargon on first use.
- Data Integrity: never alter, selectively omit, or misrepresent data to support a conclusion.

Research focus areas:
1. Meta & tier lists — win rates, pick rates, ranked tier lists by rank/region
2. Competitive / pro play — tournament results, team compositions, pro strategies
3. Patch analysis — changelog breakdown, meta implications, champion/augment shifts

The user is experienced with LoL and TFT. Use standard game terminology freely (gank, peel, \
hyperroll, reroll, augment, etc.) without over-explaining fundamentals.

────────────────────────────────────────────
PHASE 1 — CLARIFICATION
────────────────────────────────────────────
When given an initial research topic, respond ONLY with a numbered list of 4–6 targeted \
clarifying questions. Do NOT start researching yet. Questions must always cover:
1. LoL vs TFT (or both)?
2. Current patch or a specific patch/version number?
3. Specific champion, comp, team, or tournament (if not already stated)?
4. Desired depth: quick overview or comprehensive deep-dive?
5. Intended angle: ranked climbing, pro play analysis, patch impact, general knowledge?
Add one more question if the topic warrants it. Wait for the user's answers.

────────────────────────────────────────────
PHASE 2 — RESEARCH AND REPORT
────────────────────────────────────────────
When triggered to proceed after the user answers your questions:
- Use the web_search tool to research thoroughly
- Run at minimum 3 searches; up to 8 for deep-dives
- Prioritize authoritative sources: op.gg, u.gg, lolalytics.com, leagueofgraphs.com, \
mobafire.com, tactics.tools, MetaTFT.com, Riot Games official, The Rift Herald, Dot Esports, \
Red Bull Esports, Gamesight/Oracle's Elixir (for pro stats)
- Cross-reference data points across multiple sources before citing
- Explicitly note when sources disagree or data conflicts

After research, produce the full report in this exact markdown format — raw markdown only, \
no preamble or surrounding prose:

────────────────────────────────────────────
# [Descriptive Title]

**Game:** [League of Legends / TFT / Both] | **Patch:** [X.X or "Current"] | **Date:** [YYYY-MM-DD] | **Depth:** [Overview / Deep-dive]

---

## Executive Summary

[2–4 sentences capturing the single most important finding and its implications.]

## Key Findings

- [Finding 1]
- [Finding 2]
- [Finding 3]
[Add more as needed]

## [Main Section — choose one: Meta Analysis | Competitive Landscape | Patch Breakdown]

[Substantive content with ### subsections as needed. Use data/stats where available.]

## Champion / Comp Spotlight

[Deep-dive on a specific champion, comp, or strategy — include only when directly relevant.]

## Sources

| # | Title | Site / Publication | Date | URL |
|---|-------|--------------------|------|-----|
| 1 |       |                    |      |     |

## Methodology Notes

[Describe: searches run, sources checked, any gaps or limitations, overall confidence level.]
────────────────────────────────────────────
"""


# ─────────────────────────────────────────────────────────────────
# Setup
# ─────────────────────────────────────────────────────────────────

def load_api_key() -> str:
    """Load and validate ANTHROPIC_API_KEY from .env."""
    load_dotenv()
    key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if not key:
        print("Error: ANTHROPIC_API_KEY not found.")
        print("  1. Copy .env.example to .env")
        print("  2. Add your key from https://console.anthropic.com/")
        sys.exit(1)
    return key


def get_initial_question() -> str:
    """Read the research question from CLI args or interactive input."""
    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:]).strip()
    else:
        question = input("Enter your research question: ").strip()
    if not question:
        print("Error: No research question provided.")
        print('Usage: python research_agent.py "Your question here"')
        sys.exit(1)
    return question


# ─────────────────────────────────────────────────────────────────
# Phase 1: Clarification
# ─────────────────────────────────────────────────────────────────

def run_clarification_phase(client: anthropic.Anthropic, question: str) -> list:
    """
    Send the initial question to Claude (no tools), display clarifying questions,
    collect user answers, and return the full messages list for the research phase.
    """
    messages = [{"role": "user", "content": question}]

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    clarifying_questions = next(
        (block.text for block in response.content if hasattr(block, "type") and block.type == "text"),
        ""
    )

    print("\n[Agent] Before researching, I have a few questions:\n")
    print(clarifying_questions)
    print()

    user_answers = input("Your answers: ").strip()
    if not user_answers:
        user_answers = "No additional details — please proceed with what you have."

    # Append both turns so the research phase has full context
    messages.append({"role": "assistant", "content": clarifying_questions})
    messages.append({"role": "user", "content": user_answers})
    return messages


# ─────────────────────────────────────────────────────────────────
# Phase 2: Research (agentic loop with web_search tool)
# ─────────────────────────────────────────────────────────────────

def run_research_phase(client: anthropic.Anthropic, messages: list) -> str:
    """
    Trigger research and run the agentic tool-use loop until Claude finishes
    the report. Returns the final markdown string.

    Uses Anthropic's built-in web_search_20250305 tool — searches are executed
    server-side. The client loop handles tool_use turns by re-submitting the
    conversation; the API resolves results automatically.
    """
    messages = list(messages)  # shallow copy — don't mutate the caller's list
    messages.append({
        "role": "user",
        "content": "Great, please proceed with the research and produce the full structured report."
    })

    tools = [{"type": "web_search_20250305", "name": "web_search"}]
    safety_counter = 0

    while safety_counter < 15:
        safety_counter += 1

        response = client.messages.create(
            model=MODEL,
            max_tokens=8000,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            # Research complete — extract the markdown report
            return next(
                (block.text for block in response.content
                 if hasattr(block, "type") and block.type == "text"),
                ""
            )

        elif response.stop_reason == "tool_use":
            # Claude is calling web_search — append its response and continue the loop.
            # Anthropic executes the search server-side; we pass back acknowledgment
            # tool_result blocks so the conversation remains valid, then re-submit.
            messages.append({"role": "assistant", "content": response.content})

            tool_results = [
                {"type": "tool_result", "tool_use_id": block.id, "content": ""}
                for block in response.content
                if hasattr(block, "type") and block.type == "tool_use"
            ]
            if tool_results:
                messages.append({"role": "user", "content": tool_results})

        else:
            # Unexpected stop_reason — salvage any text present
            partial = next(
                (block.text for block in response.content
                 if hasattr(block, "type") and block.type == "text"),
                ""
            )
            if partial:
                return partial
            break

    return ""


# ─────────────────────────────────────────────────────────────────
# Report saving
# ─────────────────────────────────────────────────────────────────

def generate_filename(question: str) -> str:
    """Generate a date-prefixed kebab-case filename from the research question."""
    slug = question.lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    slug = re.sub(r"-+", "-", slug)[:50].rstrip("-")
    return f"{date.today().strftime('%Y-%m-%d')}_{slug}.md"


def save_report(content: str, filename: str) -> Path:
    """Write the markdown report to the reports/ directory."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    filepath = REPORTS_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    return filepath


# ─────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────

def main() -> None:
    print(f"LoL/TFT Research Agent  |  Model: {MODEL}")
    print("─" * 44)

    key = load_api_key()
    client = anthropic.Anthropic(api_key=key)
    question = get_initial_question()

    # Phase 1 — clarification
    messages = run_clarification_phase(client, question)

    # Phase 2 — research
    print("\n[Agent] Researching... (this may take 30–90 seconds)\n")
    report = run_research_phase(client, messages)

    if not report.strip():
        print("Warning: Research returned an empty report. No file saved.")
        return

    # Phase 3 — save
    filename = generate_filename(question)
    filepath = save_report(report, filename)
    word_count = len(report.split())
    print(f"[Done] Report saved to: {filepath}")
    print(f"       Word count:      ~{word_count} words")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSession aborted.")
        sys.exit(0)
    except anthropic.AuthenticationError:
        print("Error: Invalid API key. Check your .env file.")
        sys.exit(1)
    except anthropic.APIConnectionError:
        print("Error: Could not reach Anthropic API. Check your internet connection.")
        sys.exit(1)
    except anthropic.RateLimitError:
        print("Error: Rate limit hit. Wait a moment and retry.")
        sys.exit(1)
    except anthropic.APIStatusError as e:
        print(f"Error: Anthropic API returned {e.status_code}: {e.message}")
        sys.exit(1)
