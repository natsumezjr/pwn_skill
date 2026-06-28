"""无缓冲模式与 `_shortbuf[1]`：`_IONBF` 并不等于没有 buffer 指针。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="userland.file.buffer.unbuffered_shortbuf",
    title="无缓冲与 _shortbuf[1]",
    domain="userland",
    topic="file.buffer",
    aliases=["_IONBF", "_IO_UNBUFFERED", "shortbuf", "1 byte buffer"],
    summary="无缓冲并不是「没有 buffer」：`setvbuf(..., _IONBF)` 对应 flags 里的 `_IO_UNBUFFERED`，libc 往往把 `_IO_buf_base` 指到 FILE 内部的 `_shortbuf`，形成 1 字节窗口，写入后很快进入 `_IO_do_write`。",
    context=(
        "初学时容易把 `_IONBF` 理解成「所有缓冲指针都应为 NULL」。"
        "但在 glibc 实现里，无缓冲更多意味着「不在堆上维护大块缓冲、尽快刷到内核」，"
        "FILE 结构里仍可能有一个极小的「占位窗口」指向 `_shortbuf`。"
    ),
    questions=[
        "`setvbuf` 的 mode=2（`_IONBF`）与 `_flags` 里的 `_IO_UNBUFFERED` 是什么关系？",
        "为什么无缓冲时仍能看到非空的 `_IO_buf_base`？",
        "写入一个字节后，控制流通常如何走到 `_IO_do_write`？",
    ],
    explanation=(
        "1. `_IONBF` 是 `setvbuf` 的接口常量；`_IO_UNBUFFERED` 是 `_flags` 中的位（常见值为 `0x2`）。\n"
        "2. 「无缓冲」在实现上通常是：不使用大块堆缓冲，而是使用 FILE 内嵌的 `_shortbuf[1]` 作为极小临时区。\n"
        "3. 典型布局：`_IO_buf_base` 约等于 `&fp->_shortbuf`，`_IO_buf_end` 约等于 `&fp->_shortbuf + 1`，"
        "也就是合法可写区间只有 1 字节。\n"
        "4. 一旦往这个窗口写入，很快就会触发刷新路径（`_IO_do_write`），把数据推到内核层 fd。\n\n"
        "因此在审计 IO 利用时：看到 `_IO_UNBUFFERED` 仍要检查 `_IO_buf_*` 指针，"
        "它们可能指向结构体自身内部而不是堆。"
    ),
    source_locations=[
        SourceLocation(version="glibc 2.35+", file="libio/setvbuf.c", symbols=["setvbuf"]),
        SourceLocation(version="glibc 2.35+", file="libio/libioP.h", symbols=["_IO_UNBUFFERED"]),
        SourceLocation(version="glibc 2.35+", file="libio/fileops.c", symbols=["_IO_do_write"]),
    ],
    key_fields=[
        Field(name="_shortbuf", meaning="内嵌 1 字节缓冲；无缓冲时常作为 buf 窗口", offset=0x83, size=1),
        Field(name="_IO_buf_base / _IO_buf_end", meaning="可能夹住 `_shortbuf` 这块 1 字节区域", offset=0x38, size=8),
        Field(name="_flags", meaning="`_IO_UNBUFFERED` 标记无堆大块缓冲策略", offset=0x0, size=4),
    ],
    gdb_commands=[
        "p/x stdout->_flags",
        "p/x (stdout->_flags & 0x2)",
        "p/x stdout->_IO_buf_base",
        "p/x stdout->_IO_buf_end",
        "p/x &stdout->_shortbuf",
        "p/x &stdout->_flags          # +0x0",
        "p/x &stdout->_IO_write_base  # +0x20",
        "p/x &stdout->_IO_write_ptr   # +0x28",
        "p/x &stdout->_IO_write_end   # +0x30",
        "p/x &stdout->_IO_buf_base    # +0x38",
        "p/x &stdout->_IO_buf_end     # +0x40",
        "p/x &stdout->_fileno         # +0x70",
        "p/x &stdout->_flags2         # +0x74",
        "p/x &stdout->_shortbuf       # +0x83",
        "p/x &stdout->_mode           # +0xc0",
    ],
    experiments=[
        Experiment(
            name="切换到 _IONBF 后观察指针",
            steps=[
                "在程序中调用 `setvbuf(stdout, NULL, _IONBF, 0)`。",
                "打印 `_flags`、`_IO_buf_base`、`_IO_buf_end`、`_shortbuf` 地址。",
            ],
            expected="应看到 `_IO_UNBUFFERED` 置位，buf 指针夹住 `_shortbuf` 附近的一字节窗口。",
        )
    ],
    pitfalls=[
        "把 `_IONBF` 与「`_IO_buf_base == NULL`」等同。",
        "忽略 `_shortbuf` 也在 FILE 结构体布局内，伪造偏移时踩到自己。",
    ],
    next_questions=[
        "行缓冲在遇到 `\\n` 时的刷新路径与无缓冲有何异同？",
        "wide stream 在 `_IONBF` 下如何表现？",
    ],
)
