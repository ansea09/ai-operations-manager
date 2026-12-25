"""Local CLI. Administration commands are not exposed as library operations."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .common import AOMError


def main(argv=None):
    parser = argparse.ArgumentParser(description="Applied Operations Management Handbook (AOM) local technical core")
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Build an immutable explicitly selected local snapshot")
    build.add_argument("--source-root", type=Path, required=True)
    build.add_argument("--selection", type=Path, required=True)
    build.add_argument("--store", type=Path, required=True)
    for name in ("activate", "rollback"):
        command = commands.add_parser(name)
        command.add_argument("--store", type=Path, required=True)
        command.add_argument("--snapshot", required=True)
        command.add_argument("--expected-current", required=True,
                             help="Current SHA-256, or 'none' for the first activation")
    for name in ("status", "call"):
        command = commands.add_parser(name)
        command.add_argument("--store", type=Path, required=True)
    policy = commands.add_parser("disposition", help="Record a current local operating disposition")
    policy.add_argument("--store", type=Path, required=True)
    policy.add_argument("--snapshot", required=True)
    policy.add_argument("--value", required=True)
    policy.add_argument("--reason", required=True)
    policy.add_argument("--decision-ref", required=True)
    policy.add_argument("--expected-revision", type=int, required=True)
    policy.add_argument("--replacement")
    package = commands.add_parser("pack-release", help="Build a trusted internal recovery bundle")
    package.add_argument("--store", type=Path, required=True)
    package.add_argument("--snapshot", required=True)
    package.add_argument("--destination", type=Path, required=True)
    package.add_argument("--source-root", type=Path, default=Path(__file__).resolve().parents[1])
    verify = commands.add_parser("verify-release")
    verify.add_argument("--bundle", type=Path, required=True)
    restore = commands.add_parser("restore-release", help="Restore a trusted bundle to a new directory")
    restore.add_argument("--bundle", type=Path, required=True)
    restore.add_argument("--destination", type=Path, required=True)
    restore.add_argument("--policy-store", type=Path, required=True)
    for name in ("serve", "stdio"):
        adapter = commands.add_parser(name, help="Run a library adapter; public HTTP requires explicit configuration")
        adapter.add_argument("--store", type=Path, required=True)
        if name == "serve":
            adapter.add_argument("--port", type=int, default=8080)
            adapter.add_argument("--public-origin", help="Exact HTTPS site origin; admits only public-profile snapshots")
            adapter.add_argument("--additional-origin", action="append", default=[],
                                 help="Additional exact HTTPS origin; repeat for each alias (at most eight origins total)")
            adapter.add_argument("--bind", choices=("127.0.0.1", "0.0.0.0"), default="127.0.0.1",
                                 help="Use 0.0.0.0 only for private managed ingress with --public-origin")
    args = parser.parse_args(argv)
    try:
        if args.command == "build":
            from .build import build as build_snapshot
            result = build_snapshot(args.source_root, args.selection, args.store)
        elif args.command in {"activate", "rollback"}:
            from .store import activate
            expected = None if args.expected_current == "none" else args.expected_current
            result = activate(args.store, args.snapshot, expected, rollback=args.command == "rollback")
        elif args.command == "status":
            from .store import status
            result = status(args.store)
        elif args.command == "disposition":
            from .admission import record_disposition
            result = record_disposition(args.store, args.snapshot, args.value, reason=args.reason,
                decision_ref=args.decision_ref, expected_revision=args.expected_revision, replacement=args.replacement)
        elif args.command == "pack-release":
            from .release import pack_release
            result = pack_release(args.store, args.snapshot, args.destination, args.source_root)
        elif args.command == "verify-release":
            from .release import verify_release
            result = verify_release(args.bundle)
        elif args.command == "restore-release":
            from .release import restore_release
            result = restore_release(args.bundle, args.destination, args.policy_store)
        elif args.command in {"serve", "stdio"}:
            try:
                if args.command == "serve":
                    from .server import run_http
                    run_http(args.store, args.port, public_origin=args.public_origin,
                             additional_origins=args.additional_origin, bind=args.bind)
                else:
                    import asyncio
                    from .mcp_adapter import run_stdio
                    asyncio.run(run_stdio(args.store))
            except ImportError as exc:
                raise AOMError("unavailable", "Install the pinned serving dependencies before starting an adapter.") from exc
            return 0
        else:
            from .library import Library
            raw = sys.stdin.buffer.read(65537)
            if len(raw) > 65536:
                raise AOMError("invalid_argument", "A request must not exceed 65536 UTF-8 bytes.")
            try:
                request = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeError) as exc:
                raise AOMError("invalid_argument", "Provide one valid UTF-8 JSON request.") from exc
            result = Library(args.store).call(request)
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 0
    except AOMError as exc:
        print(json.dumps({"status": "error", "error": {"code": exc.code, "message": exc.message}}))
        return 1
    except (OSError, ValueError, TypeError, KeyError) as exc:
        # Internal paths, source inputs and tracebacks are not public responses.
        print(json.dumps({"status": "error", "error": {
            "code": "unavailable", "message": "The local operation could not be completed."}}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
