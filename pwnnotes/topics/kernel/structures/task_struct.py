"""task_struct 与进程对象（骨架）。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="kernel.structures.task_struct",
    title="task_struct 与进程对象",
    domain="kernel",
    topic="kernel.structures",
    aliases=["struct task_struct", "current"],
    summary="`task_struct` 描述 Linux 中的一个 runnable 实体；通过 `current` 宏可以找到正在 CPU 上运行的任务，并进一步索引到 `cred`、`mm`、`files` 等子结构。",
    context=(
        "内核利用里「我在哪个进程上下文里？」几乎总是第一个坐标系问题。"
        "`task_struct` 是把漏洞原语锚定到具体进程内存视图的枢纽。"
    ),
    questions=[
        "`current` 在不同架构上的实现差异？",
        "如何从 `task_struct` 找到打开文件表与内存描述符？",
        "线程与进程在 `task_struct` 层面的关系是什么？",
    ],
    explanation=(
        "1. `task_struct` 是 Linux 内核里描述进程/线程的核心对象。\n"
        "2. 在正在执行的内核路径上，`current` 指向当前 CPU 对应的 `task_struct`。\n"
        "3. 常见后续索引：`current->cred`（权限）、`current->mm`（用户态页表/映射）、`current->files`（fd 表）等。\n\n"
        "（正文占位：后续将补充字段偏移获取方法与典型调试断点。）"
    ),
    source_locations=[
        SourceLocation(version="linux 5.x+", file="include/linux/sched.h", symbols=["struct task_struct", "current"]),
    ],
    key_fields=[
        Field(name="cred", meaning="指向权限凭证", offset=None, size=None),
        Field(name="mm", meaning="进程内存描述符；内核线程可能为 NULL", offset=None, size=None),
        Field(name="files", meaning="打开文件结构", offset=None, size=None),
    ],
    gdb_commands=[
        "lx-symbols",
        "p/x current",
        "p/x current->cred",
        "p/x init_cred",
        "p/x modprobe_path",
    ],
    experiments=[
        Experiment(
            name="syscall 入口观察 current",
            steps=[
                "在常用 syscall 上设断点（需合法调试环境）。",
                "打印 `current` 与 `current->pid`。",
            ],
            expected="`current` 非空且 pid 与预期进程一致。",
        )
    ],
    pitfalls=[
        "在内核线程上下文假设 `current->mm` 一定非空。",
        "混淆 `task_struct` 与 `thread_info` 栈布局（架构相关）。",
    ],
    next_questions=[
        "`task_struct` 与 cgroup / namespace 字段如何影响容器逃逸？",
        "如何利用 `files` 与 `fdtable` 做任意读写？",
    ],
)
