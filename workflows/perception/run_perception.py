# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Orchestrate external perception pipeline. STEPS entry point."""
from __future__ import annotations

import json
import logging

_log = logging.getLogger(__name__)


def run_perceive(goal: str, auto: bool = True) -> bool:
    from workflows.perception.fact_injector import inject_facts
    from workflows.perception.scrape import scrape_url
    from workflows.perception.search import web_search

    print("  ▶ [外部搜索]")
    results = web_search(goal)
    print(f"    {len(results)} search results")

    if not results:
        print("    No search results — skipped scraping and injection")
        return False

    print("  ▶ [网页抓取]")
    scraped = []
    for r in results[:3]:
        url = r.get("url", "")
        if url:
            content = scrape_url(url)
            if content:
                scraped.append(content)
    print(f"    {len(scraped)} pages scraped")

    print("  ▶ [事实注入]")
    facts = []
    for s in scraped:
        facts.append({
            "sub": s.get("title", goal)[:100],
            "pred": "external_reference",
            "obj": s.get("url", ""),
            "metadata": json.dumps({"source": "web_scrape", "snippet": s.get("text_content", "")[:200]}),
        })
    count = inject_facts(facts)
    print(f"    {count} facts injected into FactGraph")
    return count > 0
