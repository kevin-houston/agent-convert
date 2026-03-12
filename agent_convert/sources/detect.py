"""Auto-detect the source format of an agent directory."""
from pathlib import Path


def detect_source_format(source_dir: Path) -> str:
    """
    Inspect source_dir and return 'codex' or 'claude-code'.

    Codex indicators:
      - source_dir/config.toml with [agents] section
      - source_dir/.codex/config.toml

    Claude Code indicators:
      - .md files with YAML frontmatter containing 'name:' field
    """
    # Check for Codex config.toml
    for candidate in [source_dir / 'config.toml', source_dir / '.codex' / 'config.toml']:
        if candidate.exists():
            content = candidate.read_text(encoding='utf-8', errors='ignore')
            if '[agents.' in content or '[agents]' in content:
                return 'codex'

    # Default to claude-code (handles .md files)
    return 'claude-code'
