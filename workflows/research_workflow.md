# LoL/TFT Research Workflow

A repeatable process for producing thorough, cited research reports on
League of Legends and Teamfight Tactics topics.

---

## How to Run

```bash
# Interactive (will prompt for your question)
python research_agent.py

# Pre-supply the question (skips the first prompt)
python research_agent.py "What are the strongest TFT comps in the current patch?"
```

Reports are saved automatically to `reports/YYYY-MM-DD_topic-slug.md`.

---

## Workflow Phases

### Phase 1 — Topic Input

Provide any research question. It can be vague or specific:

| Vague | Specific |
|-------|----------|
| "Yasuo" | "Yasuo mid win rate in diamond+ EUW patch 15.4" |
| "TFT meta" | "Best hyperroll comps for ranked climbing in patch 15.3" |
| "Worlds teams" | "T1 team composition strategy at Worlds 2024 main event" |

### Phase 2 — Clarification Dialogue

The agent asks 4–6 targeted questions before researching. Answer in a
single free-text response — natural language is fine, no structured format needed.

Questions will always cover:
- **Game:** LoL vs TFT (or both)?
- **Patch:** Current patch or a specific version?
- **Subject:** Specific champion, comp, team, or tournament?
- **Depth:** Quick overview or comprehensive deep-dive?
- **Angle:** Ranked climbing, pro play analysis, patch impact assessment?

**Example exchange:**

```
Agent: Before I start researching, I have a few questions:

1. Are you interested in Yasuo in League of Legends, TFT, or both?
2. Should I focus on the current patch or a specific patch/timeframe?
3. What aspect of Yasuo are you most interested in — meta standing, build/rune
   optimization, pro play usage, or matchups?
4. What level of depth: quick overview or comprehensive deep-dive?
5. What's the intended use: ranked climbing, general knowledge, or something else?

Your answers: LoL only, current patch, ranked mid lane climbing focus,
              comprehensive deep-dive, specifically looking at best matchups
              and when to pick him
```

### Phase 3 — Automated Research

The agent runs 3–8 web searches autonomously. You'll see:

```
[Agent] Researching... (this may take 30–90 seconds)
```

Priority sources consulted:
- **Stats:** op.gg, u.gg, lolalytics.com, leagueofgraphs.com
- **TFT:** tactics.tools, MetaTFT.com
- **Guides:** mobafire.com
- **Official:** leagueoflegends.com, teamfighttactics.com (Riot Games)
- **Esports:** The Rift Herald, Dot Esports, Red Bull Esports, Oracle's Elixir

### Phase 4 — Report Generation & Save

The report is saved to `reports/` with a date-prefixed filename:

```
reports/2026-04-11_yasuo-mid-ranked-climbing.md
```

A confirmation message shows the file path and word count.

---

## Report Structure

See `templates/report_template.md` for the full skeleton.

Every report includes:

| Section | Purpose |
|---------|---------|
| **Executive Summary** | 2–4 sentence top-line finding |
| **Key Findings** | Bullet list of most important takeaways |
| **Main Section** | Meta Analysis / Competitive Landscape / Patch Breakdown |
| **Champion/Comp Spotlight** | Deep-dive when directly relevant |
| **Sources** | Full citation table with title, site, date, and URL |
| **Methodology Notes** | Search strategy, gaps, confidence level |

---

## Research Rules

All reports follow the research standards defined in `CLAUDE.md`:

1. **Accuracy First** — no speculation or fabricated data
2. **Cite Sources** — every claim attributed with title, site, and date
3. **Objectivity** — conflicting data and multiple viewpoints surfaced
4. **Acknowledge Uncertainty** — facts vs. emerging patterns clearly distinguished
5. **Scope Discipline** — stays focused; flags out-of-scope requests
6. **Clarity** — plain professional language; jargon defined on first use
7. **Data Integrity** — data presented as-is, never altered to fit a conclusion

---

## Tips

- **Be specific about rank/region** when asking meta questions —
  the meta can differ significantly between Iron and Challenger, or NA vs KR.
- **Specify patch number** if you want historical data rather than current state.
- **Use "deep-dive"** when you want comprehensive coverage including edge cases,
  matchup breakdowns, and multiple source cross-references.
- **Use "overview"** for quick answers before a ranked session.
- Reports open cleanly in VS Code (Markdown Preview), Obsidian, or any browser
  with a markdown extension.

---

---

# Elmhurst City Code Research Workflow

A repeatable process for producing thorough, cited legal research reports on
Elmhurst, IL municipal code and ordinances.

---

## How to Run

```bash
# Interactive (will prompt for your question)
python city_code_agent.py

# Pre-supply the question (skips the first prompt)
python city_code_agent.py "What are the rules for a home-based business in Elmhurst?"
```

Reports are saved to `reports/city-code_YYYY-MM-DD_topic-slug.md`.

---

## Workflow Phases

### Phase 1 — Topic Input

Any question about Elmhurst city code works. Vague or specific:

| Vague | Specific |
|-------|----------|
| "fences" | "Maximum fence height in R-1 residential zone, rear yard" |
| "home business" | "Can I run a photography studio out of my house?" |
| "noise" | "What hours are power tools prohibited under Elmhurst noise ordinance?" |
| "short-term rental" | "Is Airbnb allowed in Elmhurst and what permits are required?" |

### Phase 2 — Clarification Dialogue

The agent asks 5–6 targeted questions before researching. Answer in a single free-text
response. Questions always cover:

- **Topic area:** zoning, noise, signs, permits, parking, home occupation, etc.
- **Address / zone / property type:** residential, commercial, specific district?
- **Purpose:** permit application, compliance check, violation response, planning, dispute?
- **Depth:** quick overview of requirements vs. comprehensive deep-dive?
- **Known anchor:** specific ordinance number or code section already known?

### Phase 3 — Automated Research

The agent runs 4–10 web searches autonomously, starting with Municode:

```
[Agent] Researching... (this may take 30–90 seconds)
```

Priority sources consulted:
- **Primary:** Municode — `library.municode.com/il/elmhurst/codes/code_of_ordinances`
- **Secondary:** `elmhurst.org` (permits, fees, staff contacts, application forms)
- **State law:** `ilga.gov` (when Illinois statute governs or preempts local code)

### Phase 4 — Report Generation & Save

Report saved to `reports/` with a `city-code_` prefix:

```
reports/city-code_2026-04-11_home-occupation-elmhurst-il.md
```

A confirmation message shows the file path and word count.

---

## Report Structure

See `templates/city_code_report_template.md` for the full skeleton.

| Section | Purpose |
|---------|---------|
| **Applicable Code Sections** | Table of every § reference consulted |
| **Ordinance Text / Key Excerpts** | Exact code language + plain-English summary |
| **Key Definitions** | Defined terms from the code itself |
| **Requirements & Restrictions** | "Must do" and "must not do" bulleted lists |
| **Exemptions & Exceptions** | Carve-outs, variance pathways, grandfather clauses |
| **Penalties & Enforcement** | Fine amounts, enforcing department, appeal rights |
| **Related Code Sections** | Adjacent or cross-referenced sections |
| **Sources** | Municode links, elmhurst.org pages, ILCS citations |
| **Research Notes** | Searches run, gaps, confidence level, disclaimer |

---

## Important Limitations

1. **JavaScript-rendered pages:** Municode pages are rendered client-side. The agent uses
   web search (not direct URL fetching) to surface code content indexed by search engines.
   For very recent amendments (within 30–60 days of adoption), always verify directly at
   `library.municode.com/il/elmhurst/codes/code_of_ordinances`.
2. **This is legal information, not legal advice.** For permit applications, enforcement
   responses, or disputes, consult a licensed Illinois attorney or contact:
   - Community Development: (630) 530-3100
   - City Clerk's Office: (630) 530-3010
3. **State law preemption:** In areas like cannabis, firearms, landlord-tenant, and
   telecommunications, Illinois state law may preempt or override local ordinances.
   The agent flags these situations but cannot give a legal ruling.
