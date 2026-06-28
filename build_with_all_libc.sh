#!/bin/bash
# 将单个 .c 用 glibc-all-in-one 里已下载的各 amd64 libc 分别链接，输出到「源文件目录/out」。
# 用法：
#   ./build_with_all_libc.sh /path/to/file_labc.c
#   ./build_with_all_libc.sh                              # 默认：与本脚本同级的 FILE/file_labc.c
# 环境变量：
#   GLIBC_LIBS_ROOT  覆盖 libs 目录，默认 <learn>/glibc-all-in-one/libs

set -u

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# 脚本位于 learn/ 下：同级应有 FILE/、glibc-all-in-one/
LEARN_ROOT="$SCRIPT_DIR"

DEFAULT_SRC="$LEARN_ROOT/FILE/file_labc.c"
SRC="${1:-$DEFAULT_SRC}"

if [[ ! -f "$SRC" ]]; then
  echo "[!] 源文件不存在: $SRC" >&2
  exit 1
fi

SRC_DIR="$(cd "$(dirname "$SRC")" && pwd)"
SRC_BASE="$(basename "$SRC")"
STEM="${SRC_BASE%.c}"
OUT_DIR="$SRC_DIR/out"
GLIBC_LIBS_ROOT="${GLIBC_LIBS_ROOT:-$LEARN_ROOT/glibc-all-in-one/libs}"

if [[ ! -d "$GLIBC_LIBS_ROOT" ]]; then
  echo "[!] libc 目录不存在: $GLIBC_LIBS_ROOT" >&2
  echo "    可设置 GLIBC_LIBS_ROOT 指向 glibc-all-in-one/libs" >&2
  exit 1
fi

mkdir -p "$OUT_DIR"

GCC_FLAGS=(
  -O0 -ggdb3
  -no-pie
  -fno-stack-protector
  -Wl,-z,norelro
  -Wl,-z,lazy
)

shopt -s nullglob
entries=("$GLIBC_LIBS_ROOT"/*/)
shopt -u nullglob

if [[ ${#entries[@]} -eq 0 ]]; then
  echo "[!] 未找到子目录: $GLIBC_LIBS_ROOT/*/ " >&2
  exit 1
fi

ok=0
fail=0

for libdir in "${entries[@]}"; do
  [[ -d "$libdir" ]] || continue
  ver="$(basename "$libdir")"
  # 仅 amd64：动态链接器存在才编译
  ld_so="$libdir/ld-linux-x86-64.so.2"
  if [[ ! -f "$ld_so" ]]; then
    continue
  fi

  out_path="$OUT_DIR/${STEM}_${ver}"
  echo "[+] $ver -> $(basename "$out_path")"

  if gcc "$SRC" -o "$out_path" \
      "${GCC_FLAGS[@]}" \
      -Wl,--dynamic-linker="$ld_so" \
      -Wl,-rpath="$libdir" \
      -L"$libdir" \
      -ldl; then
    ((ok++)) || true
  else
    echo "[!] 编译失败: $ver" >&2
    ((fail++)) || true
  fi
done

echo "[=] 完成: 成功 $ok, 失败 $fail, 输出目录: $OUT_DIR"
