from .codex import CodexEmitter
from .claude_code import ClaudeCodeEmitter

TARGETS = {
    'codex': CodexEmitter,
    'claude-code': ClaudeCodeEmitter,
}
