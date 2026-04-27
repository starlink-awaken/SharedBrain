import sys
import os
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Economy.organs.reputation_ledger import ReputationLedger

def main():
    db_path = "data/db/core/reputation.db"
    if not os.path.exists(db_path):
        # Ledger __init__ will create it
        pass

    ledger = ReputationLedger(db_path=db_path)
    
    # We treat the research source as a node for reputation tracking
    source_id = "source:Journal-of-Longevity-2026"
    
    print(f"Updating reputation for {source_id} due to context-free reporting...")
    
    # Report a low-quality outcome (penalty)
    # The ledger calculation typically averages quality and success rate
    new_rep = ledger.report_outcome(source_id, success=True, quality=0.1)
    
    print(f"Success: Reputation updated for {source_id}.")
    print(f"New Reputation Score: {new_rep:.3f}")

if __name__ == "__main__":
    main()
