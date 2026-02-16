import os
import sys

# Add required paths
current_dir = os.path.dirname(os.path.abspath(__file__))
# SharedBrain root
root_dir = os.path.abspath(os.path.join(current_dir, "../../../../"))
# hybrid-cortex root
cortex_dir = os.path.join(root_dir, "08-infrastructure/02-systems/hybrid-cortex")
# argus root
argus_dir = os.path.join(root_dir, "08-infrastructure/02-systems/argus")

sys.path.append(cortex_dir)
sys.path.append(argus_dir)


def test_sensor_integration():
    try:
        from hybrid_cortex import HybridCortex

        cortex = HybridCortex(root_dir=root_dir)
        print("HybridCortex Initialized.")

        # Test normal query
        print("\n--- Testing Normal Query ---")
        response = cortex.process("Hello Cortex")
        print(f"Response: {response}")

        # Test sensor query
        print("\n--- Testing Sensor Query (/research) ---")
        # This should trigger the mock fallback since we don't have crawl4ai installed
        sensor_response = cortex.process("/research https://example.com")
        print(f"Sensor Response: {sensor_response}")

        assert "Acquired from https://example.com" in sensor_response
        print("\n[SUCCESS] Sensor integration verification passed.")

        # Test document sensor
        print("\n--- Testing Document Sensor (/read) ---")
        sensor_response = cortex.process("/read /path/to/doc.pdf")
        print(f"Sensor Response: {sensor_response}")

        # We expect a fallback response since the file doesn't exist
        assert "Error" in sensor_response or "content" in sensor_response

    except Exception as e:
        print(f"\n[FAILURE] Test failed: {e}")
        raise


if __name__ == "__main__":
    test_sensor_integration()
