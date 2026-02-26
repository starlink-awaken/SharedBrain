import os
import re
from dataclasses import dataclass
from typing import Dict, List, Optional

@dataclass
class Mutation:
    path: str
    action: str

class IntentCapture:
    """Analyzes file mutations to determine system-wide impact."""
    
    LAYER_MAP = {
        '00-origin': 'L-2',
        '01-philosophy': 'L-1',
        '02-heaven': 'L0',
        '03-vision': 'L1',
        '04-governance': 'L2',
        '05-actors': 'L3',
        '06-context': 'L3',
        '07-memory': 'L4',
        '08-infrastructure': 'L4',
        '09-output': 'L4',
        '10-support': 'L4'
    }

    def analyze(self, mutation: Mutation) -> Dict:
        pillar = mutation.path.split('/')[0]
        layer = self.LAYER_MAP.get(pillar, 'L4')
        
        # Special case: RFCs in 06-context are L2
        if '30-areas/rfc/active/' in mutation.path:
            layer = 'L2'
            
        return {
            'path': mutation.path,
            'action': mutation.action,
            'layer': layer,
            'pillar': pillar
        }

class ResonanceEngine:
    """Main engine for GCPP propagation."""
    def __init__(self):
        self.ic = IntentCapture()

    def run(self, mutations: List[Mutation]):
        for m in mutations:
            intent = self.ic.analyze(m)
            print(f'[GCPP] Detected mutation: {intent}')

if __name__ == '__main__':
    # Test run
    engine = ResonanceEngine()
    engine.run([Mutation('02-heaven/01-being/prime-axiom.md', 'UPDATE')])
