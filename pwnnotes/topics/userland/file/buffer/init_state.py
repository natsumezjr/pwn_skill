"""stdout 初始状态与 `_IO_buf_base == 0` 的含义。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="userland.file.buffer.init_state",
    title="stdout 初始状态",
    domain="userland",
    topic="file.buffer",
    aliases=["stdout init", "fbad2084", "_IO_buf_base zero"],
    summary="刚启动进程时，stdout 往往看起来「没有缓冲区」，但 `_IO_buf_base == 0` 只说明尚未完成堆缓冲分配，不等于无缓冲。",
    context=(
        "你在 gdb 里 `p stdout` 或查看 `_IO_2_1_stdout_` 时，很容易看到 `_IO_buf_base` 还是 0，"
        "于是直觉上认为「stdout 无缓冲」。这和 libc 的真实策略并不总是一致："
        "stdout 可能只是在等待第一次输出触发分配，或者后续走行缓冲/全缓冲路径。"
    ),
    questions=[
        "为什么 `_IO_buf_base == 0` 不能推出「无缓冲」？",
        "初始 `_flags` 里有哪些位能帮我判断 stdout 的真实模式？",
        "`_IO_CURRENTLY_PUTTING` / `_IO_LINE_BUF` / `_IO_UNBUFFERED` 在程序刚启动时通常是什么状态？",
    ],
    explanation=(
        "glibc 里「有没有堆缓冲区」与「是否无缓冲」是两个维度：\n\n"
        "1. `_IO_buf_base == 0` 常见于尚未调用 `_IO_file_doallocate` 为 FILE 申请堆 buffer 的阶段，"
        "它只表示写/读窗口对应的堆缓冲还没立起来，并不等价于 `_IONBF`。\n"
        "2. 是否无缓冲要看 `_flags & _IO_UNBUFFERED`（以及 setvbuf 之后的状态），"
        "这与 `_IO_LINE_BUF`、TTY 检测等逻辑耦合。\n"
        "3. 典型初始 flags（以常见 x86_64 场景为例）类似 `0xfbad2084`，通常包含 "
        "`_IO_MAGIC`、`_IO_NO_READS`、`_IO_LINKED`、`_IO_IS_FILEBUF` 等组合；"
        "此时通常还看不到 `_IO_CURRENTLY_PUTTING`、`_IO_LINE_BUF`、`_IO_UNBUFFERED` 被置位——"
        "它们往往会在第一次写入路径中被逐步设置。\n\n"
        "因此调试时建议：先看 `_flags` 的各个位，再结合 `_fileno` 是否指向 tty、以及后续是否触发 `_IO_file_doallocate`，"
        "而不是仅凭 `_IO_buf_base` 是否为 0 下结论。"
    ),
    source_locations=[
        SourceLocation(version="glibc 2.35+", file="libio/fileops.c / libio/stdfiles.c", symbols=["_IO_2_1_stdout_", "_IO_file_init"]),
        SourceLocation(version="glibc 2.35+", file="libio/libioP.h", symbols=["_IO_MAGIC", "_IO_UNBUFFERED", "_IO_LINE_BUF"]),
    ],
    key_fields=[
        Field(name="_flags", meaning="FILE 状态位集合：区分 magic、linked、无缓冲/行缓冲等", offset=0x0, size=4),
        Field(name="_IO_buf_base", meaning="堆缓冲基址；为 0 多表示尚未分配而非无缓冲", offset=0x38, size=8),
        Field(name="_IO_buf_end", meaning="堆缓冲上界指针", offset=0x40, size=8),
        Field(name="_fileno", meaning="底层 fd；与是否 tty 相关，影响行缓冲标记", offset=0x70, size=4),
    ],
    gdb_commands=[
        "p/x stdout->_flags",
        "p/x stdout->_IO_buf_base",
        "p/x stdout->_IO_buf_end",
        "p/x stdout->_fileno",
        "p/x (stdout->_flags & 0x2)   # _IO_UNBUFFERED",
        "p/x (stdout->_flags & 0x200) # _IO_LINE_BUF",
        "p/x (stdout->_flags & 0x800) # _IO_CURRENTLY_PUTTING",
        "# 常用 _IO_FILE 偏移（x86_64，可与 FILE/file.py 中 IO_FILE_FIELDS 对照）",
        "p/x &stdout->_flags          # +0x0",
        "p/x &stdout->_IO_write_base # +0x20",
        "p/x &stdout->_IO_write_ptr  # +0x28",
        "p/x &stdout->_IO_write_end  # +0x30",
        "p/x &stdout->_IO_buf_base   # +0x38",
        "p/x &stdout->_IO_buf_end    # +0x40",
        "p/x &stdout->_fileno        # +0x70",
        "p/x &stdout->_flags2        # +0x74",
        "p/x &stdout->_shortbuf     # +0x83",
        "p/x &stdout->_mode          # +0xc0",
        "x/gx ((unsigned char*)stdout)+0xd8  # vtable 指针槽位（与 FILE/file.py 布局一致）",
    ],
    experiments=[
        Experiment(
            name="观察程序启动瞬间 stdout",
            steps=[
                "编译一个最小 `main` 只在 return 前断点。",
                "在 `_start` 后尽早断下，打印 `stdout->_flags`、`_IO_buf_base`。",
                "再单步到第一次 `printf` 前后，对比 flags 与 buffer 指针变化。",
            ],
            expected="初始可能 `_IO_buf_base == 0`；第一次输出路径后 buffer 指针与部分 flags 位会发生变化。",
        )
    ],
    pitfalls=[
        "把 `_IO_buf_base == 0` 误当成 `_IONBF`。",
        "把 `_IO_IS_FILEBUF` 误解成「已经在用堆缓冲」——仍需结合指针与分配路径判断。",
        "忽略 `_fileno` 是否为 tty 对行缓冲策略的影响。",
    ],
    next_questions=[
        "第一次写入时，是哪一个函数链触发了 `_IO_file_doallocate`？",
        "wide stream / `_IO_wide_data` 存在时，stdout 的窄字符与宽字符缓冲如何交互？",
    ],
)
