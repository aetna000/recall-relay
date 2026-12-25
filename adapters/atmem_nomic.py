"""Optional local learned index. Requires Ollama with nomic-embed-text."""

import json
import sys
from atmem_local import run

if __name__ == "__main__":
    print(json.dumps(run(json.load(sys.stdin), learned=True)))
