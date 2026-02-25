import hashlib
import logging
from typing import List, Dict, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

class GeneRegistry:
    """
    Registry for GENE fragments stored in HiveMemory (RFC-014).
    """
    def __init__(self, memory, key_manager=None, auditor=None):
        self.memory = memory
        self.km = key_manager
        self.auditor = auditor
        self.capability_packs = {
            "Architect_Hardener": ["skill_coding", "skill_security", "logic_penetration_v1", "verification_v1"],
            "Security_Auditor": ["skill_security", "l0_rules_v1"],
            "Speed_Optimizer": ["skill_performance", "cache_logic_v1"]
        }

    def get_pack_fragments(self, pack_id: str) -> List[str]:
        """Returns the list of gene_ids for a given pack."""
        return self.capability_packs.get(pack_id, [])

    def load_fragments(self, gene_id: str, agent_id: str = "unknown") -> List[Dict]:
        """
        Loads fragments for a specific GENE and verifies signatures.
        """
        query = "SELECT * FROM gene_fragments WHERE gene_id = ? ORDER BY priority DESC"
        fragments = self.memory.execute_read(query, (gene_id,))
        
        verified_fragments = []
        for frag in fragments:
            content = frag["content"]
            signature = frag["signature"]
            
            if self.km and signature:
                if not self.km.verify_fragment(content, signature):
                    logger.error(f"GENE Fragment Tamper Detected! Gene={gene_id}, Fragment={frag['id']}")
                    if self.auditor:
                        self.auditor.trigger_cognitive_lock(agent_id, f"Tamper in Gene {gene_id}")
                    continue # Skip tampered fragment
            
            verified_fragments.append(frag)
            
        return verified_fragments

class ProGeneAssembler:
    """
    Multi-stage Dynamic Prompt Assembler (RFC-014).
    Implements Intent Penetration and Synaptic Plasticity.
    """
    def __init__(self, registry: GeneRegistry):
        self.registry = registry

    def assemble_pro_prompt(
        self, 
        role_class: str, 
        agent_id: str,
        task_context: str,
        global_synapse_context: Optional[str] = None
    ) -> str:
        """
        Assembles a high-density Pro-GENE prompt.
        """
        # 1. Load Logic Scaffolding fragments
        fragments = self.registry.load_fragments(role_class, agent_id)
        
        logic_blocks = []
        for frag in fragments:
            logic_blocks.append(f"[{frag['fragment_key'].upper()}]\n{frag['content']}")

        scaffolding = "\n\n".join(logic_blocks)

        # 2. Construct Pro-GENE Schema
        return f"""
[SYSTEM_PROMPT: PRO-GENE v1.0]
Role: {role_class}
Agent_ID: {agent_id}

[INTENT_PENETRATION_CONTEXT]
Current_Task: {task_context}
Global_Synapse: {global_synapse_context or "No global context provided."}

[LOGIC_SCAFFOLDING]
{scaffolding}

[VERIFICATION_PROTOCOL]
1. Intent_Deconstruction: Split goal into 10-pillar primitives.
2. Boundary_Check: Verify L0-L2 compliance before action.
3. Post_Audit: Verify result against SOUL.md aesthetics.

[CONFLICT_RESOLUTION]
Hard Logic fragments (priority > 10) override all soft traits.
"""

class IntentParsingEngine:
    """
    Analyzes user query and deconstructs it into 10-pillar primitives (RFC-014).
    """
    @staticmethod
    def deconstruct_intent(query: str, global_context: str = "") -> Dict:
        """
        Simulates intent penetration. In production, this would use a lightweight LLM call.
        """
        # Symbolic implementation
        high_impact = any(w in query.lower() for w in ["refactor", "delete", "rewrite", "l0", "l1", "governance"])
        
        return {
            "goal": query,
            "primitives": ["Code_Modification", "Axiom_Check"] if high_impact else ["Information_Retrieval"],
            "pillar_mapping": {
                "L0": "Axioms" if high_impact else "None",
                "L2": "Governance" if high_impact else "None",
                "L4": "Support"
            },
            "risk_level": "HIGH" if high_impact else "LOW",
            "requires_ethics_gate": high_impact
        }

class GeneMaster:
    """
    Legacy 70/30 Hybrid Incubation (RFC-002) + Pro-GENE Bridge (RFC-014).
    """
    @staticmethod
    def calculate_entropy_seed(
        device_fingerprint: str, temporal_epoch_hash: str, user_core_value_vector: str
    ) -> str:
        """Calculate a stable entropy seed for an agent."""
        raw = f"{device_fingerprint}:{temporal_epoch_hash}:{user_core_value_vector}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()

    @staticmethod
    def construct_hybrid_prompt(
        role_class: str, hard_logic: str, soft_traits: str, entropy_seed: str
    ) -> str:
        """Construct the legacy 70/30 hybrid prompt."""
        return f"""
[SYSTEM_PROMPT]
Role: {role_class}
Entropy Seed: {entropy_seed}

[HARD_LOGIC_70_PERCENT]
{hard_logic}

[SOFT_TRAITS_30_PERCENT]
{soft_traits}

[CONFLICT_RESOLUTION]
If Hard Logic and Soft Traits conflict, Hard Logic ALWAYS overrides.
"""
