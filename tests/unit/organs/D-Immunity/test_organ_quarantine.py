import pytest
import os
from organs.D_Immunity.organs.organ_quarantine import OrganQuarantine

@pytest.fixture
def quarantine_registry():
    db_path = "/tmp/quarantine_test.db"
    if os.path.exists(db_path):
        os.remove(db_path)
    reg = OrganQuarantine(db_path=db_path)
    yield reg
    if os.path.exists(db_path):
        os.remove(db_path)

def test_quarantine_flow(quarantine_registry):
    organ = "bos://organs/d_memory"
    
    assert quarantine_registry.is_quarantined(organ) is False
    
    quarantine_registry.quarantine(organ, reason="Too many crashes")
    assert quarantine_registry.is_quarantined(organ) is True
    
    quarantine_registry.lift(organ)
    assert quarantine_registry.is_quarantined(organ) is False

def test_quarantine_listing(quarantine_registry):
    quarantine_registry.quarantine("organ-1")
    quarantine_registry.quarantine("organ-2")
    
    list_q = quarantine_registry.get_all()
    assert len(list_q) == 2
    assert "organ-1" in [o["organ_id"] for o in list_q]
