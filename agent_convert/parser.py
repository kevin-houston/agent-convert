"""
Parse agent .md files with YAML frontmatter.

Handles the format used by agency-agents and Claude Code:

    ---
    name: Frontend Developer
    description: Expert frontend developer...
    color: cyan
    ---

    # Body content (system prompt)
    ...
"""
import re
from pathlib import Path
from typing import Optional
import yaml


def slugify(name: str) -> str:
    """Convert 'Frontend Developer' → 'frontend-developer'."""
    slug = name.lower().strip()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug


def parse_agent_file(path: Path) -> Optional[dict]:
    """
    Parse an agent .md file. Returns a dict with:
        name, slug, description, color, body, source_path

    Returns None if the file can't be parsed.
    """
    try:
        content = path.read_text(encoding='utf-8')
    except Exception:
        return None

    # Extract YAML frontmatter
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            frontmatter_str = parts[1].strip()
            body = parts[2].strip()
        else:
            frontmatter_str = ''
            body = content.strip()
    else:
        frontmatter_str = ''
        body = content.strip()

    try:
        meta = yaml.safe_load(frontmatter_str) or {}
    except yaml.YAMLError:
        meta = {}

    if not isinstance(meta, dict):
        meta = {}

    name = str(meta.get('name', path.stem))
    if not name:
        return None

    return {
        'name': name,
        'slug': slugify(name),
        'description': str(meta.get('description', '')),
        'color': str(meta.get('color', '')),
        'model': str(meta.get('model', '')),
        'examples': meta.get('examples', []),
        'body': body,
        'source_path': path,
    }


def collect_agents(source_dir: Path) -> list[dict]:
    """
    Recursively collect and parse all .md agent files from a directory.
    Skips files that fail to parse or have no name.
    Skips README.md and files in scripts/, integrations/, examples/ dirs.
    """
    SKIP_DIRS = {'scripts', 'integrations', 'examples', '.git', 'node_modules'}
    agents = []

    for path in sorted(source_dir.rglob('*.md')):
        # Skip excluded directories
        parts = set(path.relative_to(source_dir).parts[:-1])
        if parts & SKIP_DIRS:
            continue
        if path.name.lower() in ('readme.md', 'changelog.md', 'contributing.md'):
            continue

        agent = parse_agent_file(path)
        if agent:
            agents.append(agent)

    return agents
