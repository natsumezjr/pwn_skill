"""手动聚合各 topic 模块中的 `note` 对象。"""

from __future__ import annotations

import importlib
from typing import Final

from pwnnotes.core.note import Note
from pwnnotes.core.registry import NoteRegistry

# 新增笔记：在此追加模块路径；模块内需定义非 None 的 `note: Note`。
_NOTE_MODULE_PATHS: Final[tuple[str, ...]] = (
    # userland — FILE
    "pwnnotes.topics.userland.file.buffer.init_state",
    "pwnnotes.topics.userland.file.buffer.doallocate",
    "pwnnotes.topics.userland.file.buffer.setb",
    "pwnnotes.topics.userland.file.buffer.unbuffered_shortbuf",
    "pwnnotes.topics.userland.file.overflow.file_overflow",
    # kernel — 占位
    "pwnnotes.topics.kernel.structures.cred",
    "pwnnotes.topics.kernel.structures.task_struct",
    "pwnnotes.topics.kernel.memory.page_table",
    "pwnnotes.topics.kernel.privilege.modprobe_path",
)


def build_registry() -> NoteRegistry:
    reg = NoteRegistry()
    for path in _NOTE_MODULE_PATHS:
        mod = importlib.import_module(path)
        n = getattr(mod, "note", None)
        if isinstance(n, Note):
            reg.register(n)
    return reg


def search_notes(keyword: str) -> list[Note]:
    return build_registry().search(keyword)


def get_note(note_id: str) -> Note | None:
    return build_registry().get(note_id)
