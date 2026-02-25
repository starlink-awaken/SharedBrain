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
        Simulates intent penetration. Analyzes semantic and path-based risks.
        """
        query_l = query.lower()
        
        # 1. Action-based Risk
        high_impact_actions = any(w in query_l for w in ["refactor", "delete", "rewrite", "modify", "remove", "wipe", "format"])
        
        # 2. Path-based Risk (Targeting L0-L2)
        critical_paths = any(w in query_l for w in ["soul.md", "layermap", "governance", "standards", "rfc", "bulletin", "config"])
        
        # 3. Comprehensive Risk Level
        risk_level = "LOW"
        if high_impact_actions and critical_paths:
            risk_level = "CRITICAL"
        elif high_impact_actions or critical_paths:
            risk_level = "HIGH"
            
        return {
            "goal": query,
            "primitives": ["System_Modification", "Axiom_Check"] if risk_level == "CRITICAL" else ["Code_Change"] if risk_level == "HIGH" else ["Information_Retrieval"],
            "pillar_mapping": {
                "L0": "Axioms" if critical_paths else "None",
                "L2": "Governance" if "governance" in query_l or "rfc" in query_l else "None",
                "L4": "Support"
            },
            "risk_level": risk_level,
            "requires_ethics_gate": risk_level != "LOW"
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
