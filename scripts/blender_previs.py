#!/usr/bin/env python3
"""Check the local Blender runtime or create and reopen a synthetic previs."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "skills/blender-core/scripts/run_in_blender.py"
SCENE = ROOT / "scripts/blender_previs_scene.py"
MIN = (5, 2)


def invoke(*args):
    result = subprocess.run([sys.executable, str(RUNNER), *map(str, args)],
                            capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode != 0:
        raise RuntimeError((result.stdout or result.stderr).strip() or "Blender launch failed")
    return result.stdout.strip()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="check Blender path and version; write no files")
    smoke = commands.add_parser("smoke", help="generate a clean test scene in a new directory")
    smoke.add_argument("--out", type=Path, default=ROOT / "out/shot-smoke")
    smoke.add_argument("--stills", action="store_true", help="render three 16:9 sample PNGs")
    args = cli.parse_args()
    try:
        exe = invoke("--which")
        version = json.loads(invoke("--expr",
                                    'import bpy,json; print("@@JSON@@"+json.dumps(list(bpy.app.version)))'))
        if tuple(version[:2]) < MIN:
            raise RuntimeError(f"Blender {'.'.join(map(str, version))} found; 5.2+ is required.")
        print(json.dumps({"blender": exe, "version": version}, ensure_ascii=False))
        if args.command == "check":
            return 0
        dest = args.out.resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.mkdir(exist_ok=False)
        blend = dest / "shot-smoke.blend"
        created = json.loads(invoke(SCENE, "--", "--out", dest,
                                    *(["--stills"] if args.stills else [])))
        verified = json.loads(invoke("--blend", blend, SCENE, "--", "--inspect"))
        if not created.get("ok") or not verified.get("ok") or not blend.stat().st_size:
            raise RuntimeError("The generated scene or reopen checks failed.")
        if args.stills:
            for frame in (1, 150, 300):
                path = dest / f"frame-{frame:03}.png"
                if not path.is_file() or not path.stat().st_size:
                    raise RuntimeError(f"Missing or empty rendered frame: {path.name}")
        report = {**verified, "blend": blend.name, "stills": args.stills}
        (dest / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
        print(f"OK: {blend} (reopened and verified)")
        return 0
    except (OSError, RuntimeError, ValueError) as error:
        print(f"Blender previs: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
