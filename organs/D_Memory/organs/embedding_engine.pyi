import numpy as np

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

class EmbeddingEngine(BaseMembrane):
    def __new__(cls) -> EmbeddingEngine: ...
    def get_embedding(self, text: str) -> np.ndarray | None: ...
