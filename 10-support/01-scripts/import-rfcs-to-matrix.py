import os
import json
import subprocess


def import_rfcs():
    rfc_dir = "06-context/30-areas/rfc/active"
    if not os.path.exists(rfc_dir):
        print("No active RFCs found.")
        return

    rfcs = [f for f in os.listdir(rfc_dir) if f.endswith(".md")]
    print(f"Found {len(rfcs)} active RFCs. Importing...")

    for rfc in rfcs:
        rfc_id = rfc.replace(".md", "")
        cmd = [
            "python3",
            "08-infrastructure/02-systems/matrix/cli.py",
            "add-node",
            "--id",
            rfc_id,
            "--pillar",
            "6",
            "--layer",
            "1",
            "--name",
            f"RFC: {rfc_id}",
            "--type",
            "CONTEXT",
            "--status",
            "ACTIVE",
        ]
        subprocess.run(cmd, check=False)

        if "genesis" in rfc_id.lower() and rfc_id != "rfc--genesis-protocol-v1":
            subprocess.run(
                [
                    "python3",
                    "08-infrastructure/02-systems/matrix/cli.py",
                    "add-relation",
                    "--source",
                    "03-Genesis",
                    "--target",
                    rfc_id,
                    "--relation_type",
                    "COMPOSES",
                ],
                check=False,
            )


if __name__ == "__main__":
    import_rfcs()
