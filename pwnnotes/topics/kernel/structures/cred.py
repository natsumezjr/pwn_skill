"""cred 结构体与权限字段（骨架）。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="kernel.structures.cred",
    title="cred 结构体与权限字段",
    domain="kernel",
    topic="kernel.structures",
    aliases=["struct cred", "uid gid", "euid egid"],
    summary="`struct cred` 保存进程的权限凭证；许多内核利用最终都会落到改写 uid/gid 字段或配合 `commit_creds` 完成提权。",
    context=(
        "当你在内核漏洞里拿到任意写或类型混淆时，常会问：「我该改哪里才能变成 root？」"
        "`cred` 是最直观的答案之一，但具体字段布局、RCU 替换机制与 hardened 配置会显著影响打法。"
    ),
    questions=[
        "`cred` 与 `task_struct` 之间如何关联？",
        "只修改 `uid` 而不动 `euid` 是否足够？",
        "新版内核有哪些针对 `cred` 篡改的缓解？",
    ],
    explanation=(
        "1. `cred` 保存进程权限相关信息（真实/有效/保存的 uid/gid、capabilities 等）。\n"
        "2. 经典提权思路之一是通过任意写覆盖 `cred` 中的 `uid/gid/euid/egid/fsuid/fsgid` 等字段，使安全检查认为进程已具备高权限。\n"
        "3. 另一条常见路线是把 `current->cred` 换成 `init_cred`，或调用 `commit_creds(prepare_kernel_cred(0))`；"
        "本笔记先建立结构认知，后续再在 `kernel.privilege` 主题中补齐与任意写原语组合的细节。\n\n"
        "（正文占位：后续将补充具体版本结构体布局与调试截图要点。）"
    ),
    source_locations=[
        SourceLocation(version="linux 5.x+", file="include/linux/cred.h", symbols=["struct cred", "commit_creds"]),
    ],
    key_fields=[
        Field(name="uid / gid", meaning="真实用户/组 ID", offset=None, size=None),
        Field(name="euid / egid", meaning="有效 ID：多数权限检查看它", offset=None, size=None),
        Field(name="fsuid / fsgid", meaning="文件系统层使用的 ID", offset=None, size=None),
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
            name="在 QEMU+gdb 中定位 cred",
            steps=[
                "使用带符号的 vmlinux 启动 gdb 远程调试。",
                "在已知可触发断点的 syscall 内打印 `current->cred`。",
            ],
            expected="能看到非空 `cred` 指针；若 `lx-symbols` 不可用，仅记录裸指针亦有助于后续笔记补充。",
        )
    ],
    pitfalls=[
        "把 `cred` 与用户态 `passwd` 记录混淆。",
        "忽略 capability / securebits 等其他仍可能阻止提权的因素。",
    ],
    next_questions=[
        "`prepare_kernel_cred` / `commit_creds` 的调用约束是什么？",
        "SMEP/SMAP 存在时，改 cred 之后返回用户态还要注意什么？",
    ],
)
