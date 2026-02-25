import sqlite3
import json
from pathlib import Path
from datetime import datetime

class GovernanceFeedbackLearner:
    """
    Learns from governance violations and generates defensive GENE patches.
    """
    def __init__(self, audit_db="l0_audit.db", hive_memory=None):
        self.audit_db = audit_db
        self.hive_memory = hive_memory # HiveMemory instance for GENE storage

    def analyze_violations(self):
        """Analyzes audit logs to identify high-risk patterns."""
        if not Path(self.audit_db).exists():
            return []

        conn = sqlite3.connect(self.audit_db)
        cursor = conn.cursor()
        
        # Identify frequent targets of violations
        cursor.execute("""
            SELECT details, COUNT(*) as count 
            FROM audit_logs 
            WHERE violation_type != 'SYSTEM'
            GROUP BY details 
            HAVING count > 2
        """)
        patterns = cursor.fetchall()
        conn.close()
        
        return patterns

    def generate_defensive_genes(self):
        """Generates Pro-GENE fragments based on identified patterns."""
        patterns = self.analyze_violations()
        generated_genes = []

        for detail, count in patterns:
            # Extract filename/path if possible
            # Logic: Create a "Hardened Rule" fragment
            gene_id = "gov_hardened_rule_" + datetime.now().strftime("%Y%m%d")
            content = f"RULE: Any access to '{detail}' requires Circle-0 authorization due to {count} recent violations."
            
            gene_fragment = {
                "gene_id": "System_Governance",
                "fragment_key": f"hardened_{hash(detail)}",
                "content": content,
                "priority": 50, # High priority
                "signature": "AUTO_GEN_LEARNED"
            }
            
            if self.hive_memory:
                self._persist_gene(gene_fragment)
                generated_genes.append(gene_fragment)
        
        return generated_genes

    def _persist_gene(self, fragment):
        """Saves the generated GENE to HiveMemory."""
        query = """
            INSERT INTO gene_fragments (gene_id, fragment_key, content, priority, signature)
            VALUES (?, ?, ?, ?, ?)
        """
        self.hive_memory.execute_write(query, (
            fragment["gene_id"], 
            fragment["fragment_key"], 
            fragment["content"], 
            fragment["priority"], 
            fragment["signature"]
        ))

if __name__ == "__main__":
    # Integration test snippet
    print("Governance Learner active.")
