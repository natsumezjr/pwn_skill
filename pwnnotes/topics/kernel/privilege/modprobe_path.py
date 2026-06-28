"""modprobe_path 提权（骨架）。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="kernel.privilege.modprobe_path",
    title="modprobe_path 提权",
    domain="kernel",
    topic="kernel.privilege",
    aliases=["modprobe", "/proc/sys/kernel/modprobe", "binfmt"],
    summary="`modprobe_path` 指向内核在处理未知文件格式时调用的用户态助手路径；经典任意写利用会把它改写到可控脚本，再触发一次非法 magic 的执行路径。",
    context=(
        "当你已经能写全局内核变量，但还不能直接执行用户态 shellcode 时，"
        "`modprobe_path` 是一个「把内核事件转成 root 命令执行」的老牌出口。"
    ),
    questions=[
        "触发未知 binfmt 的具体条件是什么？",
        "新版本内核对 `modprobe_path` 做了哪些限制？",
        "与 `core_pattern` 提权相比各有什么前提？",
    ],
    explanation=(
        "1. `modprobe_path` 是经典内核任意写提权目标之一。\n"
        "2. 修改后，可在系统尝试执行未知格式二进制时，让内核按该路径调用用户态程序（历史上常被滥用为 root shell 跳板）。\n"
        "3. 具体触发条件、路径长度、命名空间隔离与新内核缓解将另行补充。\n\n"
        "（正文占位：后续将整理稳定触发脚本与版本差异表。）"
    ),
    source_locations=[
        SourceLocation(version="linux 5.x+", file="kernel/kmod.c", symbols=["modprobe_path"]),
    ],
    key_fields=[
        Field(name="modprobe_path", meaning="内核保存的可执行路径字符串缓冲区", offset=None, size=None),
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
            name="只读确认符号（笔记级）",
            steps=[
                "在可调试内核中打印 `modprobe_path` 字符串内容（只读观察）。",
            ],
            expected="指向发行版默认 `/sbin/modprobe` 或等价路径；具体因配置而异。",
        )
    ],
    pitfalls=[
        "在容器或受限 mount 命名空间中误以为一定能触发全局 modprobe。",
        "忽略路径需以 `\\0` 结尾等字符串细节导致利用失败。",
    ],
    next_questions=[
        "`modprobe_path` 与 `CONFIG_STATIC_USERMODEHELPER_PATH` 如何互斥？",
        "如何与 file 权限、LSM 规则联动评估可行性？",
    ],
)
