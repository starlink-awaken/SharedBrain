from trust_circle_factory import CircleFactory
import os
import re
import uuid
import subprocess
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
            return
            
        with open(file_path, 'r') as f:
            content = f.read()
            
        if new_item in content:
            return
            
        print(f'[IndexUpdater] Updating {file_path} -> {section_header}')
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
        return f"- **{intent['filename']}**: {intent['action']} in {intent['layer']} ({intent['pillar']})"

class SafetyInterceptor:
    """Blocks or allows updates based on impact layer."""
    
    HIGH_IMPACT_LAYERS = ['L-2', 'L-1', 'L0', 'L1', 'L2']
    
    def needs_confirmation(self, layer: str) -> bool:
        return layer in self.HIGH_IMPACT_LAYERS

class ResonanceEngine:
    """Main engine for GCPP propagation."""
    def __init__(self):
        self.ic = IntentCapture()
        self.updater = IndexUpdater()
        self.semantic = SemanticAdapter()
        self.safety = SafetyInterceptor()
        self.resonance_id = str(uuid.uuid4())[:8]
        self.circle_factory = CircleFactory()

    def get_mutations_from_git(self) -> List[Mutation]:
        try:
            cmd = ['git', 'diff', 'HEAD', '--name-status']
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            mutations = []
            for line in result.stdout.strip().split('\n'):
                if not line: continue
                parts = line.split(None, 1)
                if len(parts) < 2: continue
                status, path = parts
                action = 'UPDATE' if status == 'M' else 'CREATE' if status == 'A' else 'DELETE'
                mutations.append(Mutation(path, action))
            return mutations
        except subprocess.CalledProcessError:
            return []

    def propagate(self, intent: Dict):
        layer = intent['layer']
        if self.safety.needs_confirmation(layer):
            print(f'[Safety] HIGH IMPACT detected ({layer}). Skip auto-propagation.')
            return
            
        self._execute_propagation(intent)

    def _execute_propagation(self, intent: Dict):
        pillar = intent['pillar']
        filename = intent['filename']
        layer = intent['layer']
        
        # Wave 1: Pillar INDEX
        self.updater.update(f'{pillar}/INDEX.md', '## Directory', f'- [{filename}](./{filename})')
        
        # Wave 2: RFC / Bulletin
        if layer == 'L2' and 'rfc--' in filename:
            self.updater.update('06-context/30-areas/rfc/INDEX.md', '## Active RFCs', f'- [{filename}](./active/{filename})')
            summary = self.semantic.suggest_prose_update(intent)
            self.updater.update('08-infrastructure/01-hive/Bulletin.md', '## Recent Updates', f'{summary} (Resonance: {self.resonance_id})')
            
        
        # Wave 4: Governance - Trust Circle Creation
        if '.conductor/tracks/' in intent['path'] and intent['action'] == 'CREATE':
            track_id = intent['path'].split('/')[-2]
            self.circle_factory.create_circle(track_id=track_id, allowed_paths=[intent['path']])
        # Wave 3: Global Feature Registry (if applicable)
        if layer in ['L1', 'L2']:
            self.updater.update('06-context/30-areas/capabilities/system-features.md', '### V5.2 演化功能', f'- **{filename}**: Automated integration via GCPP.')

    def run(self, mutations: Optional[List[Mutation]] = None):
        if mutations is None:
            mutations = self.get_mutations_from_git()
            
        if not mutations:
            print('[GCPP] No mutations detected.')
            return

        print(f'[GCPP] Starting resonance wave {self.resonance_id}...')
        for m in mutations:
            intent = self.ic.analyze(m)
            self.propagate(intent)

if __name__ == '__main__':
    engine = ResonanceEngine()
    engine.run()
