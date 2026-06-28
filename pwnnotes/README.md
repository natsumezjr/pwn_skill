# pwnnotes

面向 CTF pwn 学习的**可复用结构化笔记库**：用 Python dataclass 描述笔记元数据，通过 CLI 浏览、搜索并导出统一 Markdown。

本仓库目录中的 `FILE/` 等实验工程不会被本包改写；`pwnnotes` 只作为并列的知识库存在。

## 项目目标

- 把分散在实验脚本、gdb 会话和脑内的结论，沉淀成可检索的 `Note`。
- **从一开始区分 userland 与 kernel**，避免不同安全域的知识点混在同一棵 `topics` 树下。
- 通过 `MarkdownRenderer` 强制统一输出章节，贴合「情境引入 → 问题思考 → 解决问题 → … → 引入新的问题」的阅读顺序。

## userland / kernel 分层

- `pwnnotes/topics/userland/`：glibc、`FILE`/libio、heap、ELF、rtld、userland ROP 等。
- `pwnnotes/topics/kernel/`：进程结构、内存、原语、提权出口、缓解、kernel ROP 等。

**Note.id 命名约定**：必须带域前缀，例如 `userland.file.buffer.doallocate`、`kernel.structures.cred`。不要使用 `file.buffer.*` 这类缺少 `userland.` / `kernel.` 的 id。

## 如何新增一条笔记

1. 在合适的子目录新建 `something.py`（保持 userland/kernel 分区不变）。
2. 在模块顶层定义 `note: Note = Note(...)`，填好 `id` / `domain` / `topic` 等字段。
3. 打开 `pwnnotes/core/search.py`，把你的模块路径追加到 `_NOTE_MODULE_PATHS` 元组中。
4. 运行 `python -m pwnnotes.cli list` 确认注册成功。

占位文件可以写 `note = None`，此时**不要**把它加入 `_NOTE_MODULE_PATHS`，直到内容就绪。

## CLI 示例

在 `learn/` 根目录（与 `pwnnotes/`、`FILE/` 同级）执行：

```bash
python -m pwnnotes.cli list
python -m pwnnotes.cli list --domain userland
python -m pwnnotes.cli list --domain kernel
python -m pwnnotes.cli show userland.file.buffer.doallocate
python -m pwnnotes.cli search shortbuf
python -m pwnnotes.cli search cred
python -m pwnnotes.cli gdb userland.file.buffer.doallocate
python -m pwnnotes.cli fields userland.file.buffer.doallocate
```

也可使用 `python -m pwnnotes`，效果等同于调用 CLI。

## 当前已注册笔记列表

### userland

| id | title |
| --- | --- |
| `userland.file.buffer.init_state` | stdout 初始状态 |
| `userland.file.buffer.doallocate` | `_IO_file_doallocate` |
| `userland.file.buffer.setb` | `_IO_setb` |
| `userland.file.buffer.unbuffered_shortbuf` | 无缓冲与 `_shortbuf[1]` |
| `userland.file.overflow.file_overflow` | `_IO_new_file_overflow` |

### kernel

| id | title |
| --- | --- |
| `kernel.structures.cred` | cred 结构体与权限字段 |
| `kernel.structures.task_struct` | task_struct 与进程对象 |
| `kernel.memory.page_table` | Linux kernel page table |
| `kernel.privilege.modprobe_path` | modprobe_path 提权 |

## 依赖

- Python 3.10+
- 标准库 only

## 与实验目录的关系

`_IO_FILE` 字段偏移在 userland FILE 笔记的 GDB 命令中与 `FILE/file.py` 里的 `IO_FILE_FIELDS` 保持一致（如 `_shortbuf` `0x83`、vtable `0xd8` 等），便于你在 gdb 与 exploit 脚本间对照。
