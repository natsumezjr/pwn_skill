"""命令行入口。"""

from __future__ import annotations

import argparse
import sys

from pwnnotes.core.renderer import MarkdownRenderer
from pwnnotes.core.search import build_registry


def _cmd_list(args: argparse.Namespace) -> int:
    reg = build_registry()
    notes = reg.list_notes(domain=args.domain)
    for n in notes:
        print(f"{n.id}\t{n.title}")
    return 0


def _cmd_show(args: argparse.Namespace) -> int:
    reg = build_registry()
    note = reg.get(args.note_id)
    if note is None:
        print(f"unknown note: {args.note_id}", file=sys.stderr)
        return 1
    print(MarkdownRenderer().render(note), end="")
    return 0


def _cmd_search(args: argparse.Namespace) -> int:
    reg = build_registry()
    for n in reg.search(args.keyword):
        print(f"{n.id}\t{n.title}\t{n.domain}\t{n.topic}")
        if n.summary:
            print(f"  summary: {n.summary}")
    return 0


def _cmd_gdb(args: argparse.Namespace) -> int:
    reg = build_registry()
    note = reg.get(args.note_id)
    if note is None:
        print(f"unknown note: {args.note_id}", file=sys.stderr)
        return 1
    for cmd in note.gdb_commands:
        print(cmd)
    return 0


def _cmd_fields(args: argparse.Namespace) -> int:
    reg = build_registry()
    note = reg.get(args.note_id)
    if note is None:
        print(f"unknown note: {args.note_id}", file=sys.stderr)
        return 1
    for f in note.key_fields:
        off = hex(f.offset) if f.offset is not None else "?"
        sz = str(f.size) if f.size is not None else "?"
        print(f"{f.name}\t{off}\t{sz}\t{f.meaning}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="pwnnotes", description="Userland / kernel pwn 结构化笔记 CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="列出所有笔记 id 与 title")
    p_list.add_argument("--domain", choices=("userland", "kernel"), default=None)

    p_show = sub.add_parser("show", help="输出完整 Markdown 笔记")
    p_show.add_argument("note_id")

    p_search = sub.add_parser("search", help="按关键字搜索")
    p_search.add_argument("keyword")

    p_gdb = sub.add_parser("gdb", help="仅输出 gdb_commands")
    p_gdb.add_argument("note_id")

    p_fields = sub.add_parser("fields", help="仅输出 key_fields")
    p_fields.add_argument("note_id")

    args = p.parse_args(argv)
    if args.cmd == "list":
        return _cmd_list(args)
    if args.cmd == "show":
        return _cmd_show(args)
    if args.cmd == "search":
        return _cmd_search(args)
    if args.cmd == "gdb":
        return _cmd_gdb(args)
    if args.cmd == "fields":
        return _cmd_fields(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
