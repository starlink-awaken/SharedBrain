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
        parts = mutation.path.split('/')
        pillar = parts[0]
        layer = self.LAYER_MAP.get(pillar, 'L4')
        
        # Special case: RFCs in 06-context are L2
        if '30-areas/rfc/active/' in mutation.path:
            layer = 'L2'
            
        return {
            'path': mutation.path,
            'filename': parts[-1],
            'action': mutation.action,
            'layer': layer,
            'pillar': pillar
        }

class IndexUpdater:
    """Handles idempotent updates to index files."""
    
    def update(self, file_path: str, section_header: str, new_item: str):
        if not os.path.exists(file_path):
            print(f'[IndexUpdater] Skip: {file_path} not found')
            return
            
        with open(file_path, 'r') as f:
            content = f.read()
            
        # Check if item already exists
        if new_item in content:
            return
            
        print(f'[IndexUpdater] Updating {file_path} -> {section_header}')
        # Find section and append
        pattern = rf'({re.escape(section_header)}.*?)(\n\n|\Z)'
        if re.search(pattern, content, re.DOTALL):
            new_content = re.sub(pattern, rf'\1\n{new_item}\2', content, flags=re.DOTALL)
        else:
            new_content = content.rstrip() + f'\n\n{section_header}\n{new_item}\n'
            
        with open(file_path, 'w') as f:
            f.write(new_content)

class SemanticAdapter:
    """Handles semantic updates to prose documents."""
    
    def suggest_prose_update(self, intent: Dict) -> str:
        # Prototype: generate a semantic summary for README/Bulletin
        return f"- **{intent['filename']}**: {intent['action']} in {intent['layer']} ({intent['pillar']})"

class ResonanceEngine:
    """Main engine for GCPP propagation."""
    def __init__(self):
        self.ic = IntentCapture()
        self.updater = IndexUpdater()
        self.semantic = SemanticAdapter()

    def propagate(self, intent: Dict):
        path = intent['path']
        layer = intent['layer']
        pillar = intent['pillar']
        filename = intent['filename']
        
        # Wave 1: Pillar INDEX update
        pillar_index = f'{pillar}/INDEX.md'
        self.updater.update(pillar_index, '## Directory', f'- [{filename}](./{filename})')
        
        # Wave 2: RFC specific propagation
        if layer == 'L2' and 'rfc--' in filename:
            self.updater.update('06-context/30-areas/rfc/INDEX.md', '## Active RFCs', f'- [{filename}](./active/{filename})')
            summary = self.semantic.suggest_prose_update(intent)
            self.updater.update('08-infrastructure/01-hive/Bulletin.md', '## Recent Updates', summary)

        # Wave 3: Governance update
        if layer in ['L0', 'L1', 'L2']:
            self.updater.update('04-governance/INDEX.md', '## Active Standards', f'- [{filename}](./03-standards/{filename})')

    def run(self, mutations: List[Mutation]):
        for m in mutations:
            intent = self.ic.analyze(m)
            print(f'[GCPP] Detected mutation: {intent}')
            self.propagate(intent)

if __name__ == '__main__':
    # Example run
    engine = ResonanceEngine()
    engine.run([Mutation('06-context/30-areas/rfc/active/rfc--test--20260226.md', 'CREATE')])
