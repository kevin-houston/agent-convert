# agent-convert

Translate agent definitions between harness formats.

Write your agents once in Claude Code's `.md` format. Convert to any supported harness.

## Supported targets

| Target | Format | Install path |
|--------|--------|-------------|
| `codex` | `config.toml` + `agents/*.toml` | `.codex/` or `~/.codex/` |

More targets planned: `opencode`, `cursor`, `gemini-cli`, `aider`, `windsurf`.

## Install

```bash
cd tools/agent-convert
pip install -e .
```

## Usage

```bash
# Convert agency-agents to Codex format → dist/codex/
agent-convert --source ./agency-agents --target codex

# Install directly into current project's .codex/
agent-convert --source ./agency-agents --target codex --install

# Install globally into ~/.codex/
agent-convert --source ./agency-agents --target codex --install --global

# Pull from GitHub directly
agent-convert --source github:msitarzewski/agency-agents --target codex --install

# List available targets
agent-convert --list-targets

# Verbose output (show all written files)
agent-convert --source ./agency-agents --target codex -v
```

## Codex setup after install

1. Enable multi-agent in Codex:
   ```
   /experimental → Enable Multi-agents
   ```
   Or add to `config.toml`:
   ```toml
   [features]
   multi_agent = true
   ```

2. Use agents in prompts:
   ```
   Use the frontend-developer agent to build this component.
   ```

3. Or in a team definition's process.md, reference agents by their slug name
   (e.g. `frontend-developer`, `backend-architect`).

## Agent format (input)

Standard Claude Code / agency-agents format:

```markdown
---
name: Frontend Developer
description: Expert frontend developer...
color: cyan
---

# Frontend Developer Agent Personality

You are **Frontend Developer**...
```

## Output format (Codex)

`config.toml`:
```toml
[features]
multi_agent = true

[agents]
max_threads = 12
max_depth = 2

[agents.frontend-developer]
description = "Expert frontend developer..."
config_file = ".codex/agents/frontend-developer.toml"
```

`agents/frontend-developer.toml`:
```toml
# Frontend Developer
model = "inherit"

developer_instructions = '''
# Frontend Developer Agent Personality

You are **Frontend Developer**...
'''
```

## Extending with new targets

Add a file to `agent_convert/targets/<name>.py` implementing `BaseEmitter`,
then register it in `agent_convert/targets/__init__.py`.
