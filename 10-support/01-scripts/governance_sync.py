#!/usr/bin/env python3
import os
import yaml
import argparse

# Path configuration
RULES_DIR = "04-governance/04-constraints/rules"

def load_rules(scope=None):
    active_rules = []
    if not os.path.exists(RULES_DIR):
        return []
    
    for filename in os.listdir(RULES_DIR):
        if filename.endswith(".yaml"):
            with open(os.path.join(RULES_DIR, filename), 'r', encoding='utf-8') as f:
                try:
                    data = yaml.safe_load(f)
                    if not data or "rules" not in data:
                        continue
                    
                    # Optional: filter by scope if defined in yaml (not yet implemented in rules)
                    for rule in data["rules"]:
                        if rule.get("enabled", True):
                            active_rules.append({
                                "id": rule.get("id", "N/A"),
                                "name": rule.get("name", "Unknown"),
                                "description": rule.get("description", ""),
                                "severity": rule.get("severity", "low"),
                                "layer": data.get("layer", "L2")
                            })
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
    
    return active_rules

def generate_sync_block(rules):
    if not rules:
        return ""
    
    block = "## 🛡️ [GOVERNANCE SYNC] 当前生效约束\n\n"
    block += "检测到以下强制性治理规则，请在本次会话中严格遵守：\n\n"
    
    # Sort by severity (critical first) and then by id
    severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
    sorted_rules = sorted(rules, key=lambda x: (severity_order.get(x["severity"], 4), x["id"]))
    
    for rule in sorted_rules:
        severity_tag = "🔴" if rule["severity"] == "critical" else "🟠" if rule["severity"] == "high" else "⚠️"
        block += f"- {severity_tag} **{rule['id']} - {rule['name']}**: {rule['description']} ({rule['layer']})\n"
    
    block += "\n*注意：违反以上规则的行为将被审计并可能触发 INT-1 级中断。*\n"
    return block

def main():
    parser = argparse.ArgumentParser(description="SharedBrain Governance Sync System")
    parser.add_argument("--scope", help="Filter rules by scope (e.g., coding, doc, strategy)")
    parser.add_argument("--output", help="Output format: text (default) or json", default="text")
    args = parser.parse_args()

    rules = load_rules(args.scope)
    sync_block = generate_sync_block(rules)

    if args.output == "json":
        import json
        print(json.dumps(rules, indent=2, ensure_ascii=False))
    else:
        print(sync_block)

if __name__ == "__main__":
    main()
