import pytest
import os
import sys
# Add scripts path
sys.path.append(os.path.abspath('10-support/01-scripts'))

from resonance_engine import IntentCapture, Mutation

def test_intent_capture_layer_detection():
    ic = IntentCapture()
    mutation = Mutation(path='02-heaven/01-being/prime-axiom.md', action='UPDATE')
    intent = ic.analyze(mutation)
    assert intent['layer'] == 'L0'
    assert intent['pillar'] == '02-heaven'

def test_intent_capture_action_detection():
    ic = IntentCapture()
    mutation = Mutation(path='06-context/30-areas/rfc/active/rfc--test--20260226.md', action='CREATE')
    intent = ic.analyze(mutation)
    assert intent['action'] == 'CREATE'
    assert intent['layer'] == 'L2' # RFCs are Managed (L2)
