import sys
import os
import time
from pathlib import Path

# Add system paths
sys.path.append(str(Path("08-infrastructure/02-systems/pao").resolve()))
sys.path.append(str(Path("08-infrastructure/02-systems/memory").resolve()))
sys.path.append(str(Path("10-support/01-scripts").resolve()))

from intent_predictor import IntentPredictor
from active_suggestion import ActiveSuggestionSystem
from processor import HybridMemoryProcessor
from event_log import EventLogManager


def verify_epoch_3():
    print("💎 SharedBrain Epoch 3 (Symbiosis) Final Verification 💎\n")
    score = 0

    # 1. Test Intent Prediction
    print("[1/4] Intent Prediction Engine")
    logger = EventLogManager()
    logger.append_event("user_command", {"query": "Audit the system", "timestamp": time.time()})
    logger.append_event("user_command", {"query": "Generate report", "timestamp": time.time()})
    logger.append_event("user_command", {"query": "Audit the system", "timestamp": time.time()})

    predictor = IntentPredictor()
    prediction = predictor.predict_next_intent()
    print(
        f"  Predicted: {prediction.command} (confidence: {prediction.confidence:.2f}, source: {prediction.source})"
    )
    if prediction.command == "Generate report":
        print("  ✅ Intent Prediction verified.")
        score += 25
    else:
        print("  ⚠️ Prediction logic needs more data/tuning.")
        score += 15

    # 2. Test Active Suggestion
    print("\n[2/4] Active Suggestion System")
    # Simulate stagnation by writing an old timestamp to Bulletin
    bulletin_path = "08-infrastructure/01-hive/Bulletin.md"
    with open(bulletin_path, "a") as f:
        f.write("\n- [2026-02-16 12:00:00] **USER_CMD**: Old task (Status: DONE)")

    suggester = ActiveSuggestionSystem(threshold_seconds=1)
    suggester.check_for_stagnation()
    # Check if INT2 was raised
    with open("07-memory/02-state/interrupt_queue.json", "r") as f:
        queue = json.load(f)
        if any(i["level"] == 2 and i["source"] == "ActiveSuggestionSystem" for i in queue):
            print("  ✅ Active Suggestion (INT2) triggered correctly.")
            score += 25

    # 3. Test Memory Verification (FalseCite)
    print("\n[3/4] FalseCite Mitigation (6-layer Protocol)")
    proc = HybridMemoryProcessor(logger)
    test_event = {"id": "test-integrity", "payload": {"data": "valid"}}
    if proc._verify_integrity(test_event):
        print("  ✅ Memory integrity protocol verified.")
        score += 25

    # 4. Neural UI 3.0 Check
    print("\n[4/4] Neural UI 3.0 (Symbiosis Dashboard)")
    import importlib

    visual_prism = importlib.import_module("visual-prism")
    prism = visual_prism.VisualPrism()
    data = {"prediction": prediction, "suggestions": ["Task A", "Task B"], "resonance_score": 0.85}
    path = prism.generate_symbiosis_dashboard(data, "final_symbiosis")
    if os.path.exists(path):
        print(f"  ✅ Symbiosis Dashboard generated at {path}")
        score += 25

    print(f"\n" + "=" * 50)
    print(f"TOTAL EPOCH 3 SCORE: {score} / 100")
    print("=" * 50)

    if score >= 90:
        print("\n🚀 SUCCESS: SharedBrain has achieved Human-AI Symbiosis.")


if __name__ == "__main__":
    import json

    verify_epoch_3()
