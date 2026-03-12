"""
Claude Code emitter — writes agent .md files with YAML frontmatter.

Output structure:
    <out_dir>/
        <slug>.md     # one file per agent

Install path: ~/.claude/agents/ (global) or .claude/agents/ (project)
"""
import yaml
from pathlib import Path
from .base import BaseEmitter


class ClaudeCodeEmitter(BaseEmitter):
    name = "claude-code"
    description = "Claude Code agent files (.md with YAML frontmatter) → ~/.claude/agents/"

    def emit(self) -> list[Path]:
        self.out_dir.mkdir(parents=True, exist_ok=True)
        written = []

        for agent in self.agents:
            path = self.out_dir / f"{agent['slug']}.md"
            path.write_text(self._agent_md(agent), encoding='utf-8')
            written.append(path)

        return written

    def _agent_md(self, agent: dict) -> str:
        """Generate a Claude Code .md agent file."""
        meta = {
            'name': agent['name'],
            'description': agent['description'],
        }

        # Optional fields — only include if non-empty
        if agent.get('color'):
            meta['color'] = agent['color']
        if agent.get('model') and agent['model'] != 'inherit':
            meta['model'] = agent['model']
        if agent.get('examples'):
            meta['examples'] = agent['examples']

        frontmatter = yaml.dump(
            meta,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
        ).strip()

        body = agent.get('body', '').strip()

        return f"---\n{frontmatter}\n---\n\n{body}\n"
