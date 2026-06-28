"""`_IO_file_doallocate`：为普通 FILE 申请堆缓冲。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="userland.file.buffer.doallocate",
    title="_IO_file_doallocate",
    domain="userland",
    topic="file.buffer",
    aliases=["doallocate", "BUFSIZ", "st_blksize", "tty linebuf"],
    summary="`_IO_file_doallocate` 是大多数普通 file stream 在需要堆缓冲时走的分配入口：按 `BUFSIZ` 或更小的 `st_blksize` 申请内存，并在 tty 场景下可能打开行缓冲标记。",
    context=(
        "当你跟踪第一次 `printf`/`fwrite` 时，经常会掉进 `_IO_file_doallocate`。"
        "这里决定了堆 buffer 的大小，以及是否因为终端设备而切换到行缓冲。"
        "搞清分配规则，有助于判断后续 overflow / vtable 利用里 buffer 边界在哪里。"
    ),
    questions=[
        "默认分配大小是多少？什么情况下会比 `BUFSIZ` 更小？",
        "为什么与 tty 相关时会看到 `_IO_LINE_BUF`？",
        "分配成功后 `_IO_setb` 如何把指针写回 `FILE`？",
    ],
    explanation=(
        "1. `_IO_file_doallocate` 面向「需要 libc 自己管理堆 buffer」的场景，是堆 FILE 缓冲建立的关键路径。\n"
        "2. 默认 `size = BUFSIZ`；若 `fstat` 得到的 `st_blksize > 0` 且小于 `BUFSIZ`，则 `size = st_blksize`。\n"
        "3. 若 `fd` 关联的是 tty，实现里通常会设置 `_IO_LINE_BUF`，让交互终端上的输出更「按行刷新」。\n"
        "4. `malloc(size)` 成功后，会调用 `_IO_setb(fp, p, p + size, 1)`：第三个参数是上界指针，"
        "第四个参数 `1` 表示 buffer 由 libc 拥有（非 `_IO_USER_BUF`）。\n\n"
        " exploit 角度：这里明确了堆 chunk 大小与 `_IO_buf_base/_IO_buf_end` 的初始关系，"
        "也与后续 `_IO_do_write` 选择的窗口密切相关。"
    ),
    source_locations=[
        SourceLocation(version="glibc 2.35+", file="libio/filedoalloc.c", symbols=["_IO_file_doallocate", "_IO_setb"]),
        SourceLocation(version="glibc 2.35+", file="libio/libioP.h", symbols=["_IO_LINE_BUF"]),
    ],
    key_fields=[
        Field(name="BUFSIZ", meaning="默认堆缓冲大小上界（宏，常见 8192）", offset=None, size=None),
        Field(name="st_blksize", meaning="文件系统建议块大小；可缩小实际 malloc 尺寸", offset=None, size=None),
        Field(name="_IO_buf_base/_IO_buf_end", meaning="分配后由 `_IO_setb` 写入的堆窗口", offset=0x38, size=8),
    ],
    gdb_commands=[
        "b _IO_file_doallocate",
        "fin",
        "p/x fp->_IO_buf_base",
        "p/x fp->_IO_buf_end",
        "p/x fp->_flags",
        "p/x (fp->_flags & 0x200) # _IO_LINE_BUF",
        "# _IO_FILE 常用偏移",
        "p/x &fp->_flags",
        "p/x &fp->_IO_write_base # +0x20",
        "p/x &fp->_IO_write_ptr  # +0x28",
        "p/x &fp->_IO_write_end  # +0x30",
        "p/x &fp->_IO_buf_base   # +0x38",
        "p/x &fp->_IO_buf_end    # +0x40",
        "p/x &fp->_fileno        # +0x70",
        "p/x &fp->_flags2        # +0x74",
        "p/x &fp->_shortbuf      # +0x83",
        "p/x &fp->_mode          # +0xc0",
        "x/gx ((unsigned char*)fp)+0xd8  # vtable 指针槽位",
    ],
    experiments=[
        Experiment(
            name="对比普通文件与 tty",
            steps=[
                "将程序输出重定向到文件运行一次，gdb 跟踪 `_IO_file_doallocate` 的 size。",
                "去掉重定向，对 tty 再跟踪一次，观察 `_IO_LINE_BUF` 是否出现。",
            ],
            expected="tty 场景更可能出现 `_IO_LINE_BUF`；小 blksize 可能拉低 malloc 申请长度。",
        )
    ],
    pitfalls=[
        "以为 `BUFSIZ` 永远是最终分配长度——`st_blksize` 可能更小。",
        "把 `_IO_setb` 的 `a` 参数含义记反（1=libc 拥有，0=user buf）。",
    ],
    next_questions=[
        "`_IO_setb` 释放旧 buffer 的条件是什么？",
        "wide stream 分配宽字符缓冲时，与窄字符 `doallocate` 如何配合？",
    ],
)
