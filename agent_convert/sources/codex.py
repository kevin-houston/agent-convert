"""
Source: Codex CLI multi-agent format.
Reads config.toml + agents/*.toml.

Source directory can be:
  - The project root (contains .codex/config.toml)
  - The .codex directory itself (contains config.toml)
"""
import tomllib
from pathlib import Path


def _find_config(source_dir: Path) -> tuple[Path, Path]:
    """
    Returns (config_path, project_root).
    Tries source_dir/config.toml first, then source_dir/.codex/config.toml.
    """
    direct = source_dir / "config.toml"
    if direct.exists():
        # config.toml is directly in source_dir — project_root is source_dir's parent
        # (because config_file paths like ".codex/agents/x.toml" are relative to project root)
        # BUT if source_dir IS .codex/, then project root is source_dir.parent
        # Detect by checking if source_dir ends with .codex
        if source_dir.name == '.codex':
            return direct, source_dir.parent
        # Otherwise assume source_dir is project root and config.toml is at root
        return direct, source_dir

    nested = source_dir / ".codex" / "config.toml"
    if nested.exists():
        return nested, source_dir

    raise FileNotFoundError(
        f"No config.toml found in {source_dir} or {source_dir / '.codex'}"
    )


def _deslugify(slug: str) -> str:
    """'frontend-developer' → 'Frontend Developer'"""
    return ' '.join(word.capitalize() for word in slug.split('-'))


def collect_agents(source_dir: Path) -> list[dict]:
    """
    Parse Codex multi-agent config and return normalized agent dicts.
    """
    config_path, project_root = _find_config(source_dir)

    with open(config_path, 'rb') as f:
        config = tomllib.load(f)

    agents_config = config.get('agents', {})
    if not isinstance(agents_config, dict):
        return []

    agents = []
    for key, value in agents_config.items():
        # Skip scalar settings like max_threads, max_depth
        if not isinstance(value, dict):
            continue

        slug = key
        description = value.get('description', '')
        config_file = value.get('config_file', '')

        # Load per-agent TOML if config_file is specified
        body = ''
        model = 'inherit'

        if config_file:
            # config_file is relative to project root
            agent_toml_path = project_root / config_file
            if not agent_toml_path.exists():
                # Try relative to the .codex dir as fallback
                agent_toml_path = config_path.parent / Path(config_file).name
            if not agent_toml_path.exists():
                # Try just agents/<slug>.toml next to config.toml
                agent_toml_path = config_path.parent / 'agents' / f'{slug}.toml'

            if agent_toml_path.exists():
                try:
                    with open(agent_toml_path, 'rb') as f:
                        agent_data = tomllib.load(f)
                    body = agent_data.get('developer_instructions', '').strip()
                    model = agent_data.get('model', 'inherit')
                except Exception:
                    pass

        # Also check for developer_instructions inline in config (some setups skip config_file)
        if not body:
            body = value.get('developer_instructions', '').strip()
            model = value.get('model', 'inherit')

        agents.append({
            'name': _deslugify(slug),
            'slug': slug,
            'description': description,
            'color': value.get('color', ''),
            'model': model,
            'examples': [],
            'body': body,
            'source_path': config_path,
        })

    return agents
