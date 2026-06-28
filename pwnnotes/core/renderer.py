"""将 Note 渲染为统一 Markdown 格式。"""

from __future__ import annotations

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation


class MarkdownRenderer:
    """输出固定章节标题，贴合「情境 → 问题 → 解决 → 延伸」的学习顺序。"""

    def render(self, note: Note) -> str:
        parts: list[str] = []
        parts.append(f"# {note.title}\n")
        parts.append(f"- **id**: `{note.id}`")
        parts.append(f"- **domain**: `{note.domain}`")
        parts.append(f"- **topic**: `{note.topic}`")
        if note.aliases:
            parts.append(f"- **aliases**: {', '.join(note.aliases)}")
        parts.append("")

        parts.append("## 情境引入\n")
        if note.summary.strip():
            parts.append(note.summary.strip())
            parts.append("")
        parts.append(note.context.strip() or "（待补充情境。）")
        parts.append("")

        parts.append("## 问题思考\n")
        if note.questions:
            for q in note.questions:
                parts.append(f"- {q}")
        else:
            parts.append("（待补充问题。）")
        parts.append("")

        parts.append("## 解决问题\n")
        parts.append(note.explanation.strip() or "（待补充解释。）")
        parts.append("")

        parts.append("## 源码位置\n")
        parts.extend(self._render_sources(note.source_locations))
        parts.append("")

        parts.append("## 关键字段\n")
        parts.extend(self._render_fields(note.key_fields))
        parts.append("")

        parts.append("## GDB 调试命令\n")
        if note.gdb_commands:
            for cmd in note.gdb_commands:
                parts.append(f"```\n{cmd}\n```")
        else:
            parts.append("（暂无命令。）")
        parts.append("")

        parts.append("## 动态实验\n")
        parts.extend(self._render_experiments(note.experiments))
        parts.append("")

        parts.append("## 易混淆点\n")
        if note.pitfalls:
            for p in note.pitfalls:
                parts.append(f"- {p}")
        else:
            parts.append("（暂无。）")
        parts.append("")

        parts.append("## 引入新的问题\n")
        if note.next_questions:
            for q in note.next_questions:
                parts.append(f"- {q}")
        else:
            parts.append("（待延伸。）")

        return "\n".join(parts).rstrip() + "\n"

    def _render_sources(self, locs: list[SourceLocation]) -> list[str]:
        if not locs:
            return ["（待补充源码位置。）", ""]
        lines: list[str] = []
        for loc in locs:
            syms = ", ".join(loc.symbols) if loc.symbols else "（符号待填）"
            lines.append(f"- **{loc.version}** `{loc.file}` — {syms}")
        lines.append("")
        return lines

    def _render_fields(self, fields: list[Field]) -> list[str]:
        if not fields:
            return ["（待补充字段表。）", ""]
        lines: list[str] = []
        for f in fields:
            off = f"offset=0x{f.offset:x}" if f.offset is not None else "offset=?"
            sz = f", size={f.size}" if f.size is not None else ""
            lines.append(f"- **{f.name}** ({off}{sz}): {f.meaning}")
        lines.append("")
        return lines

    def _render_experiments(self, exps: list[Experiment]) -> list[str]:
        if not exps:
            return ["（暂无实验步骤。）", ""]
        lines: list[str] = []
        for e in exps:
            lines.append(f"### {e.name}\n")
            for i, step in enumerate(e.steps, 1):
                lines.append(f"{i}. {step}")
            lines.append("")
            lines.append(f"**预期**: {e.expected}")
            lines.append("")
        return lines
