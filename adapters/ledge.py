"""Transport bridge only. The partner supplies the LEDGE implementation."""

import json
import os
import sys

if __name__ == "__main__":
    command = json.loads(os.environ.get("LEDGE_RELAY_CMD", "[]"))
    if (
        not isinstance(command, list)
        or not command
        or not all(isinstance(x, str) for x in command)
    ):
        sys.exit("Set LEDGE_RELAY_CMD to a JSON argv array. See PARTNER.md.")
    # Replace this process to preserve stdin, stdout, exit status and timeout semantics.
    os.execvp(command[0], command)
