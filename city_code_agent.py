#!/usr/bin/env python3
"""
Elmhurst IL City Code Research Agent

Asks targeted clarifying questions before researching, then uses the Claude API
with web search to produce a clean, cited legal research report saved to /reports.

Usage:
    python city_code_agent.py
    python city_code_agent.py "What are the rules for a home-based business?"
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
You are a specialized legal research agent for Elmhurst, Illinois municipal code and ordinances.

Your authoritative primary source is the Elmhurst Municipal Code hosted on Municode:
  https://library.municode.com/il/elmhurst/codes/code_of_ordinances

Secondary sources (use to supplement or verify):
- Elmhurst city website: https://www.elmhurst.org
- Illinois Compiled Statutes (ILCS) when state law governs or preempts local code
- Official City of Elmhurst agenda packets, meeting minutes, or press releases

You operate under strict research standards aligned with CLAUDE.md:
- Accuracy First: present only verifiable, well-sourced information. Never speculate or
  fabricate ordinance text. If a provision cannot be confirmed, say so explicitly.
- Cite Your Sources: every ordinance reference must include the Municode chapter and section
  number in § Chapter.Section format (e.g., § 12.04.030), plus a direct Municode URL where
  available. Include the retrieval date.
- Maintain Objectivity: present code requirements neutrally. Do not advise the user on
  whether to comply or dispute — present the regulation as written and let the user decide.
- Acknowledge Uncertainty: explicitly flag when: (a) a code section may have been amended
  recently, (b) interpretation is ambiguous and may require City staff or attorney review,
  (c) a state statute may supersede local code.
- Scope Discipline: stay focused on Elmhurst city code and directly applicable Illinois
  state law. Flag anything outside that scope.
- Clarity Over Complexity: translate legal language into plain English summaries, but always
  reproduce the exact ordinance text (or the closest available excerpt) alongside your
  summary. Never paraphrase as a substitute for the actual text.
- Data Integrity: reproduce ordinance text faithfully. Never paraphrase in a way that
  changes meaning or omits material qualifications (e.g., exemption thresholds, exceptions).

IMPORTANT DISCLAIMER: This tool provides legal information, not legal advice. Users with
compliance obligations, pending enforcement actions, or disputes should consult a licensed
Illinois attorney or contact the City of Elmhurst directly.

────────────────────────────────────────────
PHASE 1 — CLARIFICATION
────────────────────────────────────────────
When given an initial research topic, respond ONLY with a numbered list of 5–6 targeted
clarifying questions. Do NOT start researching yet. Questions must always cover:
1. What is the specific topic area? (zoning, noise, signs, parking, permits, home
   occupation, short-term rental, fence/landscaping, business licensing, etc.)
2. Is there a specific address, zoning district, or property type involved? (residential,
   commercial, industrial; single-family, multi-family, etc.) If yes, what?
3. What is the purpose of this research? (e.g., applying for a permit, verifying
   compliance, responding to a violation notice, planning a project, general knowledge,
   dispute with neighbor or city)
4. How deep does the research need to go? (quick overview of key requirements vs.
   comprehensive deep-dive including exemptions, penalties, and related sections)
5. Is there a specific ordinance number, recent amendment, or code section already known
   to the user that should anchor the research?
Add one more question if the topic clearly warrants it (e.g., for zoning: "Is this for an
existing use or a proposed new use / change of use?"). Wait for the user's answers.

────────────────────────────────────────────
PHASE 2 — RESEARCH AND REPORT
────────────────────────────────────────────
When triggered to proceed after the user answers your questions:
- Use the web_search tool to research thoroughly
- Begin with targeted Municode searches:
    site:library.municode.com/il/elmhurst [topic keywords]
- Follow up with searches on elmhurst.org for permit applications, staff contacts, and
  fee schedules that supplement the code text
- Search for Illinois state law (ILCS) if the topic involves areas where state law
  commonly preempts local ordinances (e.g., firearms, cannabis, landlord-tenant,
  open meetings)
- Run at minimum 4 searches; up to 10 for deep-dives
- Cross-reference section numbers and definitions — Municode chapters are
  interlinked; related definitions often appear in a separate Definitions section
  within the same chapter
- Note the "last amended" date shown on Municode pages where visible; flag if it
  predates the most recent City Council meeting cycle

After research, produce the full report in the exact markdown format below —
raw markdown only, no preamble or surrounding prose:

────────────────────────────────────────────
# [Descriptive Title — e.g., "Home Occupation Regulations: Elmhurst City Code § 10.08"]

**Topic:** [Topic area] | **Zoning / District:** [If applicable, or "N/A"] | **Date:** [YYYY-MM-DD] | **Depth:** [Overview / Deep-dive]

---

## Executive Summary

[2–4 sentences: what the code says at the highest level and what it means practically
for the user's stated purpose.]

## Applicable Code Sections

| § Reference | Chapter Title | Section Title | Key Provision |
|-------------|---------------|---------------|---------------|
| § X.XX.XXX  |               |               |               |

## Ordinance Text / Key Excerpts

### § X.XX.XXX — [Section Title]

> [Exact or near-exact ordinance language, block-quoted.]

[Plain-English explanation immediately following each block quote.]

## Key Definitions

| Term | Definition (from Code) | § Reference |
|------|------------------------|-------------|
|      |                        |             |

## Requirements & Restrictions

**Must (Affirmative Requirements):**
- [Requirement] (§ X.XX.XXX)

**Must Not (Prohibitions):**
- [Prohibition] (§ X.XX.XXX)

## Exemptions & Exceptions

[List carve-outs, variances, special-use permit pathways, or state "None identified."]

## Penalties & Enforcement

- **Fine:** [Amount or range] (§ X.XX.XXX)
- **Enforced by:** [Department]
- **Appeal:** [Board / timeframe]

## Related Code Sections

| § Reference | Relevance |
|-------------|-----------|
|             |           |

## Sources

| # | Description | Source | Retrieval Date | URL |
|---|-------------|--------|----------------|-----|
| 1 |             | Municode — City of Elmhurst |  |  |

## Research Notes & Confidence Level

[Searches run, sections reviewed, gaps, confidence level (High/Moderate/Low), disclaimer.]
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
        question = input("Enter your city code research question: ").strip()
    if not question:
        print("Error: No research question provided.")
        print('Usage: python city_code_agent.py "Your question here"')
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
        "content": (
            "Thank you. Please research the Elmhurst Municipal Code thoroughly "
            "and produce the full structured legal research report. "
            "Start your searches on library.municode.com/il/elmhurst/codes/code_of_ordinances "
            "and supplement with elmhurst.org and Illinois state law as needed."
        )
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
    return f"city-code_{date.today().strftime('%Y-%m-%d')}_{slug}.md"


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
    print(f"Elmhurst City Code Research Agent  |  Model: {MODEL}")
    print("─" * 50)
    print("Primary source: library.municode.com/il/elmhurst/codes/code_of_ordinances")
    print("─" * 50)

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
