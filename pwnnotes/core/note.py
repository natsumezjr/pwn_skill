"""Note 及相关 dataclass 定义。"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SourceLocation:
    """glibc / 内核源码中的符号位置。"""

    version: str
    file: str
    symbols: list[str] = field(default_factory=list)


@dataclass
class Field:
    """结构体字段说明。"""

    name: str
    meaning: str
    offset: int | None = None
    size: int | None = None


@dataclass
class Experiment:
    """可重复的调试或验证步骤。"""

    name: str
    steps: list[str]
    expected: str


@dataclass
class Note:
    """单条结构化笔记。"""

    id: str
    title: str
    domain: str
    topic: str
    aliases: list[str] = field(default_factory=list)
    summary: str = ""
    context: str = ""
    questions: list[str] = field(default_factory=list)
    explanation: str = ""
    source_locations: list[SourceLocation] = field(default_factory=list)
    key_fields: list[Field] = field(default_factory=list)
    gdb_commands: list[str] = field(default_factory=list)
    experiments: list[Experiment] = field(default_factory=list)
    pitfalls: list[str] = field(default_factory=list)
    next_questions: list[str] = field(default_factory=list)
