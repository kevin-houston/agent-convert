#!/usr/bin/env python3
"""
agent-convert — translate agent definitions between harness formats.

Usage:
    agent-convert --source <dir> --to <format> [--from <format>] [--out <dir>] [--install]
    agent-convert --source <dir> --to <format> --install [--global]
    agent-convert --list-targets

Source format is auto-detected if --from is not specified.

Examples:
    # Claude Code → Codex (auto-detected source)
    agent-convert --source ./agency-agents --to codex

    # Codex → Claude Code (auto-detected source)
    agent-convert --source ./.codex --to claude-code

    # Pull from GitHub directly
    agent-convert --source github:msitarzewski/agency-agents --to codex

    # Install directly into current project's .codex/
    agent-convert --source ./agency-agents --to codex --install

    # Install globally into ~/.codex/ (Codex) or ~/.claude/agents/ (Claude Code)
    agent-convert --source ./.codex --to claude-code --install --global

    # Force source format
    agent-convert --source ./myagents --from claude-code --to codex

    # List available formats
    agent-convert --list-targets
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .sources import SOURCES, detect_source_format
from .targets import TARGETS

# Where each target installs globally (--install --global)
GLOBAL_INSTALL_PATHS = {
    'codex': Path.home() / '.codex',
    'claude-code': Path.home() / '.claude' / 'agents',
}

# Where each target installs locally (--install, no --global)
LOCAL_INSTALL_PATHS = {
    'codex': Path('.codex'),
    'claude-code': Path('.claude') / 'agents',
}


def cmd_list_targets():
    print("Sources (--from):")
    for name in sorted(SOURCES):
        print(f"  {name}")
    print()
    print("Targets (--to):")
    for name, cls in sorted(TARGETS.items()):
        print(f"  {name:<16} {cls.description}")


def cmd_convert(args):
    source_arg = args.source
    is_github = source_arg.startswith('github:')
    tmpdir = None

    if is_github:
        slug = source_arg[len('github:'):]
        url = f'https://github.com/{slug}'
        tmpdir = Path(tempfile.mkdtemp())
        print(f"Cloning {url}...")
        result = subprocess.run(
            ['git', 'clone', '--depth=1', url, str(tmpdir)],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"Error: failed to clone {url}", file=sys.stderr)
            print(result.stderr, file=sys.stderr)
            sys.exit(1)
        source = tmpdir
    else:
        source = Path(source_arg).expanduser().resolve()

    if not source.exists():
        print(f"Error: source not found: {source}", file=sys.stderr)
        sys.exit(1)

    # Detect or use explicit source format
    source_format = args.source_format or detect_source_format(source)
    if source_format not in SOURCES:
        print(f"Error: unknown source format '{source_format}'. Use --list-targets.",
              file=sys.stderr)
        sys.exit(1)

    # Validate target
    target_name = args.target.lower()
    if target_name not in TARGETS:
        print(f"Error: unknown target '{target_name}'. Use --list-targets.", file=sys.stderr)
        sys.exit(1)

    if source_format == target_name:
        print(f"Warning: source and target are both '{source_format}'. Nothing to do.",
              file=sys.stderr)
        sys.exit(0)

    print(f"Source format: {source_format}  →  Target format: {target_name}")

    # Collect agents from source
    collect = SOURCES[source_format]
    try:
        agents = collect(source)
    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    if not agents:
        print(f"No agents found in {source}", file=sys.stderr)
        sys.exit(1)

    print(f"Found {len(agents)} agents")

    # Determine output directory
    if args.install:
        if args.glob:
            out_dir = GLOBAL_INSTALL_PATHS[target_name].expanduser().resolve()
        else:
            out_dir = LOCAL_INSTALL_PATHS[target_name].resolve()
    else:
        out_dir = Path(args.out) if args.out else Path.cwd() / 'dist' / target_name
        out_dir = out_dir.expanduser().resolve()

    # Emit
    EmitterClass = TARGETS[target_name]
    emitter = EmitterClass(agents, out_dir)
    written = emitter.emit()

    print(f"Wrote {len(written)} files to {out_dir}")
    if args.verbose:
        for path in sorted(written):
            try:
                rel = path.relative_to(out_dir)
            except ValueError:
                rel = path
            print(f"  {rel}")

    # Post-install hints
    if args.install:
        print(f"\n✓ Installed to {out_dir}")
        if target_name == 'codex':
            print("  Enable multi-agent: add [features] multi_agent = true to config.toml")
            print("  Or in Codex: /experimental → Enable Multi-agents")
        elif target_name == 'claude-code':
            print("  Agents are ready. Reference them in Claude Code sessions by name.")
    else:
        print(f"\n✓ Done. Output: {out_dir}")
        if target_name == 'codex':
            print(f"  To install: cp -r {out_dir}/. .codex/")
        elif target_name == 'claude-code':
            print(f"  To install globally: cp {out_dir}/*.md ~/.claude/agents/")

    # Cleanup temp clone
    if tmpdir:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main():
    parser = argparse.ArgumentParser(
        description='Convert agent definitions between harness formats.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    parser.add_argument('--source', '-s',
                        help='Source directory, or github:<user>/<repo>')
    parser.add_argument('--to', '-t', dest='target',
                        help='Target format (codex, claude-code)')
    parser.add_argument('--from', dest='source_format',
                        help='Source format (auto-detected if omitted)')
    parser.add_argument('--out', '-o',
                        help='Output directory (default: ./dist/<target>/)')
    parser.add_argument('--install', action='store_true',
                        help='Install to target location instead of dist/')
    parser.add_argument('--global', dest='glob', action='store_true',
                        help='With --install: write to global config (~/.codex/, ~/.claude/)')
    parser.add_argument('--list-targets', action='store_true',
                        help='List available source and target formats')
    parser.add_argument('--verbose', '-v', action='store_true',
                        help='Show all written files')

    args = parser.parse_args()

    if args.list_targets:
        cmd_list_targets()
        return

    if not args.source:
        parser.error('--source is required')
    if not args.target:
        parser.error('--to is required')

    cmd_convert(args)


if __name__ == '__main__':
    main()
