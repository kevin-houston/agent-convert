from .claude_code import collect_agents as collect_from_claude_code
from .codex import collect_agents as collect_from_codex
from .detect import detect_source_format

SOURCES = {
    'claude-code': collect_from_claude_code,
    'codex': collect_from_codex,
}
