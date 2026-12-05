"""Run Python in the open Unreal Editor through Python Remote Execution.

Examples (from the repository root):
    python tools/ue_remote.py --discover
    python tools/ue_remote.py --file tools/benchmark/stage2/probe.py
    python tools/ue_remote.py --code "import unreal; print(unreal.SystemLibrary.get_engine_version())"

The command is executed in the editor's main thread. No project files are changed
unless the supplied Python explicitly changes them.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

UE_PYTHON = Path(r"D:\Tools\UE_5.9\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
if str(UE_PYTHON) not in sys.path:
    sys.path.insert(0, str(UE_PYTHON))

import remote_execution  # type: ignore  # provided by Unreal Engine


def connect(timeout: float = 15.0, node_index: int = 0) -> remote_execution.RemoteExecution:
    config = remote_execution.RemoteExecutionConfig()
    config.multicast_group_endpoint = ("239.0.0.1", 6766)
    config.multicast_bind_address = "127.0.0.1"
    config.command_endpoint = ("127.0.0.1", 6776)
    remote = remote_execution.RemoteExecution(config)
    remote.start()
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        nodes = remote.remote_nodes
        if len(nodes) > node_index:
            node = nodes[node_index]
            print("Connected to Unreal:", json.dumps(node), flush=True)
            remote.open_command_connection(node["node_id"])
            return remote
        time.sleep(0.25)
    remote.stop()
    raise TimeoutError("No Unreal remote Python node discovered")


def main() -> int:
    parser = argparse.ArgumentParser()
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--discover", action="store_true")
    source.add_argument("--file", type=Path)
    source.add_argument("--code")
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--node-index", type=int, default=0,
                        help="Which discovered remote node to use (0 = first; useful when a -game instance also listens)")
    args = parser.parse_args()

    remote = connect(args.timeout, args.node_index)
    try:
        if args.discover:
            return 0
        if args.file:
            path = args.file.resolve()
            command = f"exec(compile(open({str(path)!r}, encoding='utf-8').read(), {str(path)!r}, 'exec'), {{'__name__': '__main__', '__file__': {str(path)!r}}})"
        else:
            command = args.code
        result = remote.run_command(command, unattended=True, raise_on_failure=False)
        print(json.dumps(result, indent=2), flush=True)
        return 0 if result.get("success") else 1
    finally:
        remote.stop()


if __name__ == "__main__":
    raise SystemExit(main())
