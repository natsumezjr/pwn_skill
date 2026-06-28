"""Linux kernel page table（骨架）。"""

from pwnnotes.core.note import Experiment, Field, Note, SourceLocation

note = Note(
    id="kernel.memory.page_table",
    title="Linux kernel page table",
    domain="kernel",
    topic="kernel.memory",
    aliases=["PTE", "PMD", "PGD", "page table walk"],
    summary="页表定义虚拟地址到物理页框的映射；内核利用里可能通过篡改页表项改变可执行/可写属性，或建立到用户页的不安全映射。",
    context=(
        "当你已经能写内核内存，但还需要让 CPU 以某种方式访问用户数据或绕过权限位时，"
        "页表往往比单纯改函数指针更底层，也更容易被忽略。"
    ),
    questions=[
        "四级/五级页表在 x86_64 上如何逐级索引？",
        "修改哪一级表项会影响多大范围的虚拟地址？",
        "direct mapping 与用户映射在页表层面的区别？",
    ],
    explanation=(
        "1. 页表决定虚拟地址到物理地址的翻译结果，并携带访问权限、NX、用户/特权等属性位。\n"
        "2. 在 kernel pwn 中，攻击者可能通过修改 PTE/PMD/PGD 等条目，"
        "改变某虚拟区间的读写执行属性，或把内核虚拟地址映射到可控物理页。\n"
        "3. 后续将结合 `PTE`/`PMD`/`PGD` 与 direct mapping 的细节分条补充。\n\n"
        "（正文占位：建议配合具体架构手册与 `ptes` 调试辅助命令扩展。）"
    ),
    source_locations=[
        SourceLocation(version="linux 5.x+", file="arch/x86/mm/", symbols=["page table", "pgd_offset", "pte_mkwrite"]),
        SourceLocation(version="linux 5.x+", file="include/linux/mm_types.h", symbols=["struct page", "pte_t"]),
    ],
    key_fields=[
        Field(name="PGD", meaning="页全局目录：顶级表项", offset=None, size=None),
        Field(name="PMD", meaning="中间目录", offset=None, size=None),
        Field(name="PTE", meaning="页表项：含物理 PFN 与权限位", offset=None, size=None),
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
            name="用户页表 walk（概念）",
            steps=[
                "在合法调试环境记录某用户虚拟地址。",
                "使用内核提供的调试辅助（若可用）查看对应 PTE。",
            ],
            expected="能看到 PFN 与权限位组合；不同内核版本命令可能略有差异。",
        )
    ],
    pitfalls=[
        "混淆内核页表与用户页表地址空间。",
        "忽略 TLB 刷新问题导致「改了表项但 CPU 仍走旧翻译」。",
    ],
    next_questions=[
        "KASLR 下如何泄露页表基址？",
        "与 `vmalloc` 区域和 direct map 的交叠如何利用？",
    ],
)
