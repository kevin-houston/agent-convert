"""Base class for format emitters."""
from pathlib import Path
from abc import ABC, abstractmethod


class BaseEmitter(ABC):
    name: str = ""
    description: str = ""

    def __init__(self, agents: list[dict], out_dir: Path):
        self.agents = agents
        self.out_dir = out_dir

    @abstractmethod
    def emit(self) -> list[Path]:
        """Write all output files. Returns list of written paths."""
        ...

    def summary(self) -> str:
        return f"{len(self.agents)} agents → {self.name} format"
