import json
import os


def main():
    output_file = "nucleus/Z-Spore/dna/materials/materials_semantic_registry.json"
    print(f"Simulating generation of {output_file}")
    # Mock: 写入一个空的注册表
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, "w") as f:
        json.dump({"SKILL": {}, "IDENTITY": {}}, f)
    print("Done.")


if __name__ == "__main__":
    main()
