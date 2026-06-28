"""笔记注册与内存内搜索。"""

from __future__ import annotations

from typing import Iterable

from pwnnotes.core.note import Note


class NoteRegistry:
    """维护 id -> Note 映射，并提供关键字搜索。"""

    def __init__(self) -> None:
        self._by_id: dict[str, Note] = {}

    def register(self, note: Note) -> None:
        if note.id in self._by_id:
            raise ValueError(f"duplicate note id: {note.id}")
        self._by_id[note.id] = note

    def get(self, note_id: str) -> Note | None:
        return self._by_id.get(note_id)

    def _haystacks(self, note: Note) -> Iterable[str]:
        yield note.id
        yield note.title
        yield note.domain
        yield note.topic
        yield note.summary
        for a in note.aliases:
            yield a
        for q in note.questions:
            yield q
        for p in note.pitfalls:
            yield p

    def search(self, keyword: str) -> list[Note]:
        if not keyword:
            return []
        kw = keyword.lower()
        out: list[Note] = []
        for note in self._by_id.values():
            if any(kw in h.lower() for h in self._haystacks(note)):
                out.append(note)
        out.sort(key=lambda n: n.id)
        return out

    def list_domains(self) -> list[str]:
        domains = {n.domain for n in self._by_id.values()}
        return sorted(domains)

    def list_topics(self, domain: str | None = None) -> list[str]:
        notes = self._by_id.values()
        if domain is not None:
            notes = [n for n in notes if n.domain == domain]
        topics = {n.topic for n in notes}
        return sorted(topics)

    def list_notes(self, domain: str | None = None) -> list[Note]:
        notes = list(self._by_id.values())
        if domain is not None:
            notes = [n for n in notes if n.domain == domain]
        notes.sort(key=lambda n: n.id)
        return notes
