"""Parse YAML and Terraform files; this does not replace terraform validate."""
from pathlib import Path

import hcl2
import yaml

root = Path(__file__).resolve().parent.parent
files = [root / "compose.yaml", *root.glob(".github/workflows/*.yml"),
         root / "ansible/playbook.yml"]
for file in files:
    with file.open(encoding="utf-8") as handle:
        yaml.safe_load(handle)
    print("YAML parsed:", file.relative_to(root))
for file in (root / "infra").glob("*.tf"):
    with file.open(encoding="utf-8") as handle:
        hcl2.load(handle)
    print("HCL parsed:", file.relative_to(root))
