---
name: seo-search-ai
description: >
  Live AI search visibility intelligence. Measures how a brand or URL actually
  appears in AI-generated answers across ChatGPT, Perplexity, Google AI Overviews,
  and Bing Copilot. Calculates Share of AI Voice (SAV), maps content gaps causing
  non-appearance, and benchmarks against competitors. Use when user says
  "AI search visibility", "Share of AI Voice", "LLM brand mentions",
  "AI answer tracking", "appear in AI answers", "ChatGPT mentions",
  "Perplexity visibility", "AIO visibility", "search-ai", "AI answer engine",
  "answer engine optimization", "AEO", or "AI search monitoring".
user-invokable: true
argument-hint: "<url or brand> [queries...]"
license: MIT
metadata:
  author: AgriciDaniel
  version: "2.0.0"
  category: seo
---

# AI Search Visibility Intelligence

**Distinct from `/seo geo`**: GEO analyzes whether a page is _optimized_ to be
cited. This skill measures what AI platforms _actually say_ about a brand today —
real answer-engine queries, real citation tracking, real content gaps.

## Core Metric: Share of AI Voice (SAV)

**SAV** = (queries where brand is mentioned in AI answer) ÷ (queries where AI
answer was generated) × 100

| SAV Range | Interpretation |
|-----------|---------------|
| 80–100% | Dominant AI presence |
| 60–79% | Strong — minor gaps |
| 40–59% | Moderate — optimization needed |
| 20–39% | Weak — significant content gaps |
| 0–19% | Invisible — urgent action required |

---

## Commands

| Command | Purpose |
|---------|---------|
| `/seo search-ai <url>` | Full AI visibility audit (auto-detect brand + queries) |
| `/seo search-ai <brand> <q1> [q2...]` | Targeted check for specific queries |
| `/seo search-ai compare <brand> <competitor>` | Head-to-head SAV comparison |
| `/seo search-ai baseline <url>` | Store SAV baseline for future tracking |
| `/seo search-ai track <url>` | Compare current SAV vs stored baseline |

---

## Analysis Protocol

### Step 1 — Brand & Query Discovery

Given a URL:
1. Fetch homepage; extract brand name and primary category/niche
2. Generate 12–15 representative queries across four intent types:

| Intent Type | Examples |
|-------------|---------|
| Generic category | "best [category] tools", "top [category] software" |
| Problem-focused | "how to [core problem]", "[problem] solution" |
| Comparison | "[brand] vs alternatives", "best [category] for [use case]" |
| Brand-direct | "[brand name] review", "[brand] pricing", "what is [brand]" |

Given a brand name + explicit queries, skip discovery and use provided queries.

### Step 2 — Platform Visibility Check

For each query, check all four platforms:

| Platform | Detection Method |
|----------|-----------------|
| **Google AI Overviews** | Fetch `https://www.google.com/search?q=[encoded-query]`; detect AIO box; extract cited sources and text; check brand mention |
| **Perplexity** | Fetch `https://www.perplexity.ai/search?q=[encoded-query]`; extract answer text and citations; check brand mention |
| **Bing Copilot** | Fetch `https://www.bing.com/search?q=[encoded-query]`; detect Copilot answer block; check brand mention |
| **ChatGPT** | Use DataForSEO `ai_optimization_chat_gpt_scraper` if available; otherwise note as unavailable |

Per query × platform, record:
- `✅ mentioned` — brand name, domain, or product name in AI answer text
- `❌ not_mentioned` — AI answer exists but brand absent
- `— no_answer` — platform did not generate an AI answer (not scored)

**Brand mention detection:** case-insensitive match on brand name, domain stem (without TLD), or known product aliases. Classify as `positive` (cited, recommended, linked) or `negative` (criticized, compared unfavorably).

### Step 3 — Content Gap Analysis

For every `❌ not_mentioned` result:
1. Extract which sources the AI answer *did* cite
2. Fetch the brand's best existing page on that topic (via WebSearch `site:[domain] [query]`)
3. Diagnose the gap type:

| Gap Type | Diagnosis | Fix |
|----------|-----------|-----|
| **Missing page** | Brand has no content on topic | Create dedicated page |
| **Weak citability** | Page exists; no self-contained 134–167 word answer block | Rewrite intro section |
| **Authority gap** | Cited sources have Wikipedia/Reddit presence; brand doesn't | Build entity presence |
| **Format mismatch** | AI prefers lists/tables; brand page uses dense prose | Restructure with H2s, lists |
| **Ranking gap** | Page ranks >10 for query | Improve organic ranking first |

### Step 4 — Competitor Benchmark (for `compare` command)

1. Run identical query set for both brand and competitor
2. Calculate SAV for each across all platforms
3. Identify queries where competitor appears but brand does not
4. For each gap: identify why competitor is cited (authority signals, content format, entity mentions)

---

## Scoring

### Per-Query Score

| Outcome | Score |
|---------|-------|
| Cited on 3–4 platforms | 100 |
| Cited on 2 platforms | 67 |
| Cited on 1 platform | 33 |
| Not cited anywhere | 0 |
| All platforms: no AI answer | excluded from score |

### Platform Weights (2026)

| Platform | Weight |
|----------|--------|
| Google AI Overviews | 40% |
| ChatGPT | 25% |
| Perplexity | 20% |
| Bing Copilot | 15% |

**Overall AI Visibility Score** (0–100) = weighted average of per-query scores across platforms.

---

## Platform Citation Profiles

| Platform | Top Citation Sources | Key Optimization Lever |
|----------|---------------------|------------------------|
| Google AIO | Top-10 ranked pages (92% of citations) | Traditional SEO + passage clarity |
| ChatGPT | Wikipedia (47.9%), Reddit (11.3%) | Entity establishment, community presence |
| Perplexity | Reddit (46.7%), Wikipedia | Community discussions, niche forums |
| Bing Copilot | Bing-indexed authoritative sites | IndexNow adoption, Bing SEO |

Only **11% of domains** are cited by both ChatGPT and Google AIO for the same
query — platform-specific signals matter.

---

## DataForSEO Integration (Optional)

If DataForSEO MCP tools are available:

| Tool | Use |
|------|-----|
| `ai_optimization_chat_gpt_scraper` | Live ChatGPT web search results for query |
| `ai_opt_llm_ment_search` | LLM brand mentions across AI platforms |
| `ai_opt_llm_ment_top_domains` | Top cited domains for target keywords |

Use these for authoritative data in place of web-scraped checks.

---

## Baseline Tracking

For `baseline` and `track` sub-commands:

- **Store path**: `~/.config/claude-seo/ai-search-baseline.json`
- **Format**:
  ```json
  {
    "url": "https://example.com",
    "brand": "Example",
    "captured_at": "2026-05-23",
    "overall_score": 54,
    "sav_percent": 46,
    "platform_scores": {
      "google_aio": 60,
      "chatgpt": 50,
      "perplexity": 40,
      "bing_copilot": 67
    },
    "query_results": [...]
  }
  ```
- `track` loads the stored baseline, runs a fresh check, and reports deltas per platform and per query.

---

## Output: AI-SEARCH-VISIBILITY.md

```markdown
# AI Search Visibility Report: [Brand]
Generated: [date]

## Overall AI Visibility Score: XX/100 | SAV: XX%

### Platform Breakdown
| Platform | Score | Cited / Tested | SAV |
|----------|-------|---------------|-----|
| Google AI Overviews | XX/100 | X/12 | XX% |
| ChatGPT | XX/100 | X/12 | XX% |
| Perplexity | XX/100 | X/12 | XX% |
| Bing Copilot | XX/100 | X/12 | XX% |

### Query-Level Results
| Query | Google AIO | ChatGPT | Perplexity | Bing | Score |
|-------|-----------|---------|------------|------|-------|
| "best [cat] tools" | ✅ | ❌ | ✅ | ❌ | 60 |
| ...  | | | | | |

## Content Gaps (Priority Order)
1. **"[query]"** — Not cited on any platform.
   - Cited instead: [Competitor A], [Competitor B]
   - Gap type: Missing page
   - Fix: Create [page type] with 134–167 word answer block targeting this query

## Top 5 Actions (by Impact)
1. **Wikipedia presence** — Unlocks ChatGPT (47.9%) + Perplexity (46.7%) citations
2. **Reddit engagement** — Answer "[query]" in r/[subreddit] (11.3% ChatGPT source)
3. **Rewrite [page URL] intro** — Add self-contained definition in first 60 words
4. **Create comparison page** — "[brand] vs [top-cited competitor]" (high AIO capture)
5. **IndexNow submission** — Boost Bing Copilot freshness signal
```

---

## Error Handling

| Scenario | Action |
|----------|--------|
| Google SERP blocks scraping | Note limitation; use DataForSEO if available; flag affected queries |
| Perplexity rate-limits | Mark queries as unavailable; score remaining platforms |
| No AI answer generated for query | Exclude from SAV denominator; note in report |
| Brand never mentioned (SAV = 0%) | Prioritize Wikipedia + Reddit gap analysis |
| DataForSEO unavailable | Proceed with WebFetch checks; note reduced confidence |
| URL unreachable | Report error clearly; do not guess brand content |

---

## Relationship to Other Skills

| Skill | Focus |
|-------|-------|
| `/seo geo` | Page-level GEO readiness (is this page *optimized* to be cited?) |
| `/seo search-ai` | Live visibility measurement (is this brand *actually* being cited?) |
| `/seo backlinks` | Traditional link authority |
| `/seo cluster` | Content architecture to cover more AI-answerable queries |

Run `/seo geo` first to fix page-level issues, then `/seo search-ai` to measure actual citation rate and identify remaining gaps.

## FLOW Integration

For prompt-guided content rewriting to improve AI citability, use
`/seo flow optimize <url>` — FLOW's 21 optimize-stage prompts complement
AI Search Visibility analysis with evidence-led rewriting workflows.
