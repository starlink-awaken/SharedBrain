import numpy as np

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class EmbeddingEngine(BaseMembrane):
    def __new__(cls): ...
    def get_embedding(self, text: str) -> np.ndarray | None: ...
