"""跨平台路径提示（笔记用，不参与运行时逻辑）。"""

from pathlib import Path

# 相对 learn/ 根目录的常见布局
LEARN_ROOT = Path(__file__).resolve().parents[2]
FILE_EXPERIMENT_DIR = LEARN_ROOT / "FILE"
GLIBC_ALL_IN_ONE = LEARN_ROOT / "glibc-all-in-one"
