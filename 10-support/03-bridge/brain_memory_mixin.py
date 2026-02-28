"""
brain_memory_mixin.py
Memory-related Brain operations: QMD, MEMRL, recall, learn, recap, sync_mind.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
_BRIDGE_DIR = Path(__file__).parent.resolve()
ROOT_DIR    = _BRIDGE_DIR.parent.parent.resolve()


class BrainMemoryMixin:
    """Memory-related Brain operations: QMD, MEMRL, recall, learn, recap,
    sync_mind."""

    # ------------------------------------------------------------------
    # qmd
    # ------------------------------------------------------------------
    def qmd(self, subcmd: str, args: list[str]) -> str:
        """
        qmd storage operations: add, get, search, index.
        """
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/matrix"))
            from qmd_store import QMDStore

            store = QMDStore(str(ROOT_DIR / "07-memory/11-qmd"))

            if subcmd == "help":
                return """📚 [qmd Storage Commands]
./brain qmd index - Show storage index stats
./brain qmd get <id> [segment] - Get node (optionally specific section)
./brain qmd search <tag> - Search by tags
./brain qmd links <id> - Get linked nodes
"""

            elif subcmd == "index":
                size = store.get_index_size()
                return f"""📊 [qmd Index Stats]
Nodes: {size['node_count']}
Index size: {size['index_chars']} chars (~{size['index_tokens_approx']} tokens)
"""

            elif subcmd == "get":
                if not args:
                    return "Usage: qmd get <id> [segment]"
                node_id = args[0]
                segment = args[1] if len(args) > 1 else None

                if segment:
                    content = store.get_segment(node_id, segment)
                    if content is None:
                        return f"Node not found: {node_id}"
                    return f"## {segment}\n\n{content}"
                else:
                    node = store.get_node(node_id, full_content=True)
                    if node is None:
                        return f"Node not found: {node_id}"
                    return f"""📄 [Node: {node_id}]
Type: {node.get('type')}
Tags: {node.get('tags')}
Links: {node.get('links')}
Score: {node.get('utility_score')}

---

{node.get('content', '')[:500]}"""

            elif subcmd == "search":
                if not args:
                    return "Usage: qmd search <tag>"
                tag = args[0]
                try:
                    results = store.search_by_tags([tag])
                    if not results:
                        return f"No nodes found with tag: {tag}"
                    output = f"🔍 [Search: tag={tag}]\n"
                    for r in results:
                        node_id = r.get('id') or r.get('path', '').split('/')[-1].replace('.qmd', '')
                        output += f"• {node_id} - score: {r.get('utility_score')}\n"
                    return output
                except Exception as e:
                    return f"Search error: {e}"

            elif subcmd == "links":
                if not args:
                    return "Usage: qmd links <id>"
                node_id = args[0]
                try:
                    results = store.search_by_links(node_id)
                    if not results:
                        return f"No linked nodes found for: {node_id}"
                    output = f"🔗 [Links: {node_id}]\n"
                    for r in results:
                        node_id = r.get('id') or r.get('path', '').split('/')[-1].replace('.qmd', '')
                        output += f"• {node_id}\n"
                    return output
                except Exception as e:
                    return f"Links error: {e}"

            else:
                return f"Unknown subcommand: {subcmd}. Run './brain qmd help' for usage."

        except Exception as e:
            return f"Error: {e}"

    # ------------------------------------------------------------------
    # memrl
    # ------------------------------------------------------------------
    def memrl(self, subcmd: str, args: list[str]) -> str:
        """MEMRL Reward Engine operations."""
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems/evolution"))
            from memrl_engine import MEMRLEngine

            engine = MEMRLEngine()

            if subcmd == "help":
                return """🧬 [MEMRL Engine Commands]
./brain memrl stats - Show engine statistics
./brain memrl intent <desc> <goal> - Capture intent
./brain memrl exp <intent_id> <action> <result> <feedback> - Add experience
./brain memrl gene <intent_id> - Distill gene from high-Q experiences
./brain memrl utility <intent_id> - Get utility score
"""

            elif subcmd == "stats":
                stats = engine.get_stats()
                return f"""🧬 [MEMRL Engine Stats]
Intents: {stats['intents']}
Experiences: {stats['experiences']}
Genes: {stats['genes']}
Avg Utility: {stats['avg_utility']:.3f}
"""

            elif subcmd == "intent":
                if len(args) < 2:
                    return "Usage: memrl intent <description> <goal> [constraints]"
                desc = args[0]
                goal = args[1]
                constraints = args[2:] if len(args) > 2 else []
                intent_id = engine.capture_intent(desc, goal, constraints)
                return f"✅ Intent captured: {intent_id}"

            elif subcmd == "exp":
                if len(args) < 4:
                    return "Usage: memrl exp <intent_id> <action> <result> <feedback>"
                intent_id = args[0]
                action = args[1]
                result = args[2]
                feedback = float(args[3])
                exp_id = engine.add_experience(intent_id, action, result, feedback)
                return f"✅ Experience added: {exp_id}"

            elif subcmd == "gene":
                if not args:
                    return "Usage: memrl gene <intent_id> [min_utility]"
                intent_id = args[0]
                min_utility = float(args[1]) if len(args) > 1 else 0.7
                gene_id = engine.distill_gene(intent_id, min_utility)
                if gene_id:
                    return f"✅ Gene distilled: {gene_id}"
                return "⚠️ No high-Q experiences found"

            elif subcmd == "utility":
                if not args:
                    return "Usage: memrl utility <intent_id>"
                intent_id = args[0]
                utility = engine.get_utility(intent_id)
                if utility is not None:
                    return f"📊 Utility: {utility:.3f}"
                return f"⚠️ Intent not found: {intent_id}"

            else:
                return f"Unknown subcommand: {subcmd}. Run './brain memrl help'"

        except Exception as e:
            return f"Error: {e}"

    # ------------------------------------------------------------------
    # recall
    # ------------------------------------------------------------------
    def recall(self, query: str, mode: str = "semantic", limit: int = 5) -> str:
        """Semantic recall from knowledge base using MemoryGateway.

        Tries vector similarity search first (requires sentence-transformers).
        Falls back to keyword search automatically if model not available.
        mode: semantic | keyword | graph
        """
        # Try MemoryGateway (vector + keyword + graph)
        try:
            sys.path.append(str(ROOT_DIR / "08-infrastructure/02-systems"))
            from memory.memory_gateway import MemoryGateway  # type: ignore
            gateway = MemoryGateway(root=ROOT_DIR)
            results = gateway.recall(query, mode=mode, limit=limit)  # type: ignore
            if results:
                output = f"\n[MEMORY_RECALL ({mode}): '{query}']\n"
                for r in results:
                    score_str = f"{r.score:.3f}" if hasattr(r, "score") else "?"
                    source = getattr(r, "source", "?")
                    path = getattr(r, "path", "?")
                    snippet = (getattr(r, "content", "") or "")[:120].replace("\n", " ")
                    output += f"- [{score_str}|{source}] {path}\n  {snippet}\n"
                return output
        except Exception:
            pass

        # Fallback: keyword scan on knowledge + metadata.json
        query_parts = query.lower().split()
        store_path = ROOT_DIR / "07-memory/03-vector/metadata.json"
        if store_path.exists():
            try:
                with open(store_path) as f:
                    store = json.load(f)
                hits = sorted(
                    [
                        (sum(1 for p in query_parts if p in k.lower() or p in v.get("summary", "").lower()), k, v)
                        for k, v in store.items()
                    ],
                    key=lambda x: x[0], reverse=True,
                )
                hits = [(s, k, v) for s, k, v in hits if s > 0]
                if hits:
                    output = f"\n[MEMORY_RECALL (keyword): '{query}']\n"
                    for _, path, meta in hits[:limit]:
                        output += f"- {path} (Ref: {meta.get('id', '?')})\n"
                    return output
            except Exception:
                pass

        knowledge_dir = ROOT_DIR / "07-memory/05-knowledge"
        if not knowledge_dir.exists():
            return "No relevant memories found."
        try:
            hits = []
            for md_file in knowledge_dir.rglob("*.md"):
                try:
                    text = md_file.read_text(encoding="utf-8", errors="ignore").lower()
                    score = sum(1 for p in query_parts if p in text)
                    if score > 0:
                        hits.append((score, md_file))
                except OSError:
                    continue
            hits.sort(key=lambda x: x[0], reverse=True)
            output = f"\n[MEMORY_RECALL (keyword fallback): '{query}']\n"
            for _, path in hits[:limit]:
                output += f"- {path.relative_to(ROOT_DIR)}\n"
            return output if hits else "No relevant memories found."
        except Exception as e:
            return f"Recall failed: {e}"

    # ------------------------------------------------------------------
    # learn
    # ------------------------------------------------------------------
    def learn(self, topic: str, content: str) -> str:
        """Persist a new learning into the long-term memory."""
        now = datetime.now()
        filename = f"learning-{topic.lower().replace(' ', '-')}-{now.strftime('%Y%m%d')}.md"
        target = ROOT_DIR / "07-memory/07-memrl" / filename

        fm = f"""---
Type: Learning
Status: ACTIVE
Owner: '{os.environ.get('SHAREDBRAIN_USER_ROLE', '@Agent')}'
Created: '{now.strftime('%Y-%m-%d')}'
Layer: L4
---

# Learning: {topic}

{content}
"""
        try:
            target.write_text(fm, encoding='utf-8')
            return f"✅ Learning persisted: {target.relative_to(ROOT_DIR)}"
        except Exception as e:
            return f"Failed to persist learning: {e}"

    # ------------------------------------------------------------------
    # recap
    # ------------------------------------------------------------------
    def recap(self, limit: int = 10) -> str:
        """Summarize the last N events to restore situational awareness."""
        if not self.memory:
            return "Error: Memory system not available."

        try:
            events = self.memory.read_all_events()
            recent = events[-limit:]

            output = f"\n[SITUATIONAL_RECAP: Last {len(recent)} events]\n"
            for ev in recent:
                ts = datetime.fromtimestamp(ev['timestamp']).strftime('%H:%M:%S')
                payload = ev.get('payload', {})
                actor = payload.get('actor', 'system')
                target = payload.get('target', 'N/A')
                output += f"[{ts}] {actor} performed {ev['type']} on {target} -> {ev['status']}\n"

            return output
        except Exception as e:
            return f"Recap failed: {e}"

    # ------------------------------------------------------------------
    # sync_mind
    # ------------------------------------------------------------------
    def sync_mind(self, task_id: str, payload: str = None) -> str:
        """
        Cognitive Handoff: Save or Load the 'Logic Snapshot' of a specific task.
        Ensures thinking continuity across different Agent sessions.
        """
        snapshot_dir = ROOT_DIR / "07-memory/14-dialectic"
        snapshot_dir.mkdir(parents=True, exist_ok=True)
        target = snapshot_dir / f"mind-snapshot-{task_id.lower()}.json"

        if payload:
            # Mode: SAVE
            try:
                data = json.loads(payload)
                full_data = {
                    "task_id": task_id,
                    "timestamp": datetime.now().isoformat(),
                    "actor": os.environ.get("SHAREDBRAIN_USER_ROLE", "@Agent"),
                    "mind_map": data,
                }
                target.write_text(json.dumps(full_data, indent=2, ensure_ascii=False))
                return f"✅ Mind Snapshot SAVED for {task_id}: {target.relative_to(ROOT_DIR)}"
            except Exception as e:
                return f"❌ Failed to save mind snapshot: {e}"
        else:
            # Mode: LOAD
            if not target.exists():
                return f"ℹ️ No mind snapshot found for task {task_id}."
            try:
                data = json.loads(target.read_text(encoding='utf-8'))
                output = f"\n[COGNITIVE_HANDOFF: {task_id}]\n"
                output += f"Last Updated: {data['timestamp']} by {data['actor']}\n"
                output += "Logic Map:\n"
                output += json.dumps(data['mind_map'], indent=2, ensure_ascii=False)
                return output
            except Exception as e:
                return f"❌ Failed to load mind snapshot: {e}"
