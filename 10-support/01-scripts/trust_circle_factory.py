import json
import os
from dataclasses import dataclass, field
from typing import List, Set

@dataclass
class TrustCircle:
    track_id: str
    allowed_layers: Set[str] = field(default_factory=set)
    allowed_paths: List[str] = field(default_factory=list)
    is_active: bool = True

    def can_access(self, path: str) -> bool:
        if not self.is_active:
            return False
        # Path-based validation
        for allowed in self.allowed_paths:
            if path.startswith(allowed):
                return True
        return False

class CircleFactory:
    """Generates and manages dynamic permission contexts."""
    def __init__(self, storage_path: str = '04-governance/03-standards/active_circles.json'):
        self.storage_path = storage_path

    def create_circle(self, track_id: str, allowed_layers: List[str] = None, allowed_paths: List[str] = None) -> TrustCircle:
        circle = TrustCircle(
            track_id=track_id,
            allowed_layers=set(allowed_layers or []),
            allowed_paths=allowed_paths or []
        )
        self._save_circle(circle)
        return circle

    def _save_circle(self, circle: TrustCircle):
        # In a real implementation, this would persist to a secure DB or JSON
        print(f'[CircleFactory] Circle {circle.track_id} registered.')

    def deactivate_circle(self, track_id: str):
        """Idempotently deactivates a trust circle."""
        print(f'[CircleFactory] Deactivating circle for track {track_id}...')
        # Real logic: Remove from active_circles.json
