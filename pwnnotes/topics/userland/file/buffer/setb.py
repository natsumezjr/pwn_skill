"""`_IO_setb`：设置 `_IO_buf_base` / `_IO_buf_end` 并处理旧缓冲释放。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="userland.file.buffer.setb",
    title="_IO_setb",
    domain="userland",
    topic="file.buffer",
    aliases=["setb", "USER_BUF", "free old buffer"],
    summary="`_IO_setb` 负责把 FILE 的缓冲窗口切到新指针上，并在适当时机 `free` 掉旧的 libc 管理缓冲，同时通过最后一个参数声明缓冲归属。",
    context=(
        "在 `_IO_file_doallocate` 或 `setvbuf` 一类路径末尾，你总会看到 `_IO_setb`。"
        "如果误以为它只是简单赋值两个指针，就会漏掉「旧堆块何时被释放」以及 `_IO_USER_BUF` 语义——"
        "而这在伪造 FILE 或迁移 buffer 指针时非常关键。"
    ),
    questions=[
        "什么时候会 `free` 旧的 `_IO_buf_base`？",
        "参数 `a=1` 与 `a=0` 分别如何影响 `_IO_USER_BUF`？",
        "如果旧 buffer 是用户提供的，libc 会不会错误地 `free` 它？",
    ],
    explanation=(
        "`_IO_setb(fp, b, eb, a)` 的核心职责是更新 `_IO_buf_base` 与 `_IO_buf_end`：\n\n"
        "1. 若原来已经存在 buffer，且不是 `_IO_USER_BUF`（即旧缓冲由 libc malloc），"
        "在切换到新指针之前会对旧 base 调用 `free`。\n"
        "2. `a == 1`：表示新缓冲由 libc 管理，会清除 `_IO_USER_BUF`。\n"
        "3. `a == 0`：表示用户提供缓冲，会设置 `_IO_USER_BUF`，libc 不应在后续把它当 malloc 块释放。\n\n"
        "这条规则解释了为什么随意伪造 `_IO_buf_base` 可能导致 double free / 非法 free，"
        "也解释了 `setvbuf` 使用栈上数组时必须走 user buf 路径。"
    ),
    source_locations=[
        SourceLocation(version="glibc 2.35+", file="libio/genops.c", symbols=["_IO_setb"]),
    ],
    key_fields=[
        Field(name="_IO_buf_base", meaning="缓冲起始指针", offset=0x38, size=8),
        Field(name="_IO_buf_end", meaning="缓冲末尾指针（上界）", offset=0x40, size=8),
        Field(name="_flags", meaning="含 `_IO_USER_BUF` 位：标记用户缓冲", offset=0x0, size=4),
    ],
    gdb_commands=[
        "b _IO_setb",
        "p/x fp->_IO_buf_base",
        "p/x fp->_IO_buf_end",
        "p/x (fp->_flags & 1) # _IO_USER_BUF",
        "p/x &fp->_flags          # +0x0",
        "p/x &fp->_IO_write_base  # +0x20",
        "p/x &fp->_IO_write_ptr   # +0x28",
        "p/x &fp->_IO_write_end   # +0x30",
        "p/x &fp->_IO_buf_base    # +0x38",
        "p/x &fp->_IO_buf_end     # +0x40",
        "p/x &fp->_fileno         # +0x70",
        "p/x &fp->_flags2         # +0x74",
        "p/x &fp->_shortbuf       # +0x83",
        "p/x &fp->_mode           # +0xc0",
    ],
    experiments=[
        Experiment(
            name="setvbuf 栈缓冲",
            steps=[
                "在栈上分配 unsigned char buf[1024]，调用 `setvbuf(stdout, buf, _IOFBF, sizeof buf)`。",
                "断在 `_IO_setb`，观察最后一个参数是否为 0，以及 `_IO_USER_BUF` 是否被置位。",
            ],
            expected="应看到 user buf 路径：`a=0` 且 `_IO_USER_BUF` 置位，libc 不会把 buf 当 malloc 释放。",
        )
    ],
    pitfalls=[
        "伪造 FILE 时把 `_IO_USER_BUF` 清掉却指向栈/静态区，导致后续 `free` 崩溃。",
        "忘记旧 buffer 释放条件，误以为改指针永远无副作用。",
    ],
    next_questions=[
        "`setbuffer` / `setlinebuf` 在内部如何落到 `_IO_setb`？",
        "wide buffer 指针更新是否走类似逻辑？",
    ],
)
