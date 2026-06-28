"""`_IO_new_file_overflow`：输出方向切换、flush 与换行语义。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="userland.file.overflow.file_overflow",
    title="_IO_new_file_overflow",
    domain="userland",
    topic="file.overflow",
    aliases=["overflow", "_IO_CURRENTLY_PUTTING", "flush newline", "EOF flush"],
    summary="`_IO_new_file_overflow` 处理「输出缓冲区装不下更多数据」与方向切换：理解 `_IO_CURRENTLY_PUTTING`、写窗口三指针与 `_IO_do_write` 触发条件，是 FILE 利用链里的关键拼图。",
    context=(
        "当你在做 FSOP / House of Apple 一类题目时，常常需要让控制流经过 `_IO_overflow`。"
        "如果仍把 `_IO_CURRENTLY_PUTTING` 理解成「某一次 puts 正在执行」，"
        "就会读不懂为什么有时要先补齐写窗口，有时 `ch == EOF` 会触发刷新。"
    ),
    questions=[
        "`_IO_CURRENTLY_PUTTING` 表达的「状态」到底是什么？",
        "full buffered 与 line/unbuffered 下，`write_end` 相对 `buf_end` 可能有什么不同？",
        "哪些条件会调用 `_IO_do_write`？",
    ],
    explanation=(
        "1. `_IO_CURRENTLY_PUTTING` 表示 FILE 当前处于输出方向（putting），不是「某次 puts 调用栈帧」的语义。\n"
        "2. 若没有 `_IO_CURRENTLY_PUTTING` 或 `_IO_write_base == NULL`，函数会尝试初始化/切换到合适的写窗口。\n"
        "3. 全缓冲下 `write_end` 往往与 `buf_end` 对齐；行缓冲或无缓冲场景下，`write_end` 可能被压到 `write_ptr`，"
        "也就是「可写空间」变窄，这会改变你心目中 buffer 边界的图像。\n"
        "4. `ch == EOF` 常作为显式 flush 信号，会驱动 `_IO_do_write`。\n"
        "5. 当 `write_ptr == buf_end` 时，需要先把缓冲刷出以腾出空间。\n"
        "6. 若设置了 `_IO_UNBUFFERED`，或 `_IO_LINE_BUF` 且 `ch == '\\n'`，也会走 `_IO_do_write`。\n\n"
        "这些条件共同决定：伪造 FILE 时，哪些指针组合能稳定触发写路径、哪些会提前 flush 或提前返回。"
    ),
    source_locations=[
        SourceLocation(version="glibc 2.35+", file="libio/fileops.c", symbols=["_IO_new_file_overflow", "_IO_do_write"]),
    ],
    key_fields=[
        Field(name="_IO_write_base", meaning="写窗口起始", offset=0x20, size=8),
        Field(name="_IO_write_ptr", meaning="写指针：下一段待写入位置", offset=0x28, size=8),
        Field(name="_IO_write_end", meaning="写窗口上界；与 buf_end 关系随缓冲模式变化", offset=0x30, size=8),
        Field(name="_IO_buf_base", meaning="底层缓冲基址", offset=0x38, size=8),
        Field(name="_IO_buf_end", meaning="底层缓冲上界", offset=0x40, size=8),
        Field(name="_flags", meaning="含 `_IO_CURRENTLY_PUTTING`、`_IO_LINE_BUF`、`_IO_UNBUFFERED` 等", offset=0x0, size=4),
    ],
    gdb_commands=[
        "b _IO_new_file_overflow",
        "p/x fp->_flags",
        "p/x (fp->_flags & 0x800)  # _IO_CURRENTLY_PUTTING",
        "p/x (fp->_flags & 0x200)  # _IO_LINE_BUF",
        "p/x (fp->_flags & 0x2)    # _IO_UNBUFFERED",
        "p/x fp->_IO_write_base",
        "p/x fp->_IO_write_ptr",
        "p/x fp->_IO_write_end",
        "p/x fp->_IO_buf_base",
        "p/x fp->_IO_buf_end",
        "# 常用 _IO_FILE 偏移（与 FILE/file.py IO_FILE_FIELDS 一致）",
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
            name="对比 full vs line 的 write_end",
            steps=[
                "对同一程序分别使用默认 stdout 与 `setlinebuf`。",
                "在 `_IO_new_file_overflow` 入口打印三写指针与 `_IO_buf_*`。",
            ],
            expected="行缓冲下更容易观察到与 `\\n`、`_IO_LINE_BUF` 相关的 `_IO_do_write` 触发。",
        )
    ],
    pitfalls=[
        "把 `_IO_CURRENTLY_PUTTING` 理解成短生命周期调用标志而非模式位。",
        "假设 `write_end` 永远等于 `buf_end`——在 line/unbuffered 下未必成立。",
        "忽略 `ch == EOF` 作为 flush 入口的特殊行为。",
    ],
    next_questions=[
        "`_IO_flush_all_lockp` / chain 遍历与单个 FILE overflow 如何组合？",
        "wide `_IO_WOVERFLOW` 与窄 `_IO_overflow` 在 vtable 利用里如何取舍？",
    ],
)
