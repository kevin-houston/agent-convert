"""
Source: Claude Code / agency-agents format.
Reads .md files with YAML frontmatter.
"""
from pathlib import Path
from ..parser import collect_agents, parse_agent_file

__all__ = ['collect_agents', 'parse_agent_file']
