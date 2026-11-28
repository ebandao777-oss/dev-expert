#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (C) 2026 智慧&半岛 · https://www.52yuer.cn
# SPDX-License-Identifier: GPL-3.0-or-later
# 本文件是 dev-expert（编程专家.Skill）的一部分：可依 GPL-3.0-or-later 再分发与修改，
# 但不提供任何担保；完整条款见包根 LICENSE.txt 或 https://www.gnu.org/licenses/。
"""PostToolUse hook (GLOBAL): 写源码后校验文件为合法 UTF-8。

对齐 编码规范：本环境 PHP 默认 UTF-8，Windows 下误用 GBK 保存会静默损坏中文。
仅对文本类源文件生效。非阻断：发现非 UTF-8 时经 PostToolUse JSON 契约回显 AI，exit 0。
其他故障静默 exit 0。
"""
import sys
import os

_HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HOOKS_DIR)
import ledger_common as LC  # noqa: E402

TEXT_EXT = {".php", ".html", ".htm", ".js", ".css", ".json", ".py", ".md",
            ".txt", ".xml", ".sql", ".conf", ".ini", ".cfg"}


def main():
    data, _err = LC.read_stdin_payload()
    if not isinstance(data, dict):
        return 0

    tool_input = LC.tool_input_of(data)
    path = (
        tool_input.get("filePath")
        or tool_input.get("file_path")
        or tool_input.get("path")
        or ""
    )
    if not path:
        return 0
    path = os.path.abspath(path)
    if os.path.splitext(path)[1].lower() not in TEXT_EXT:
        return 0
    if not os.path.isfile(path):
        return 0

    try:
        with open(path, "rb") as f:
            data_bytes = f.read()
    except Exception:
        return 0

    try:
        data_bytes.decode("utf-8")
    except UnicodeDecodeError:
        LC.emit_context(["[UTF8-WARN] 文件不是合法 UTF-8 编码（可能是 GBK 损坏），"
                         "请转 UTF-8 保存（编码规范）"])  # PostToolUse 送达契约
    return 0


if __name__ == "__main__":
    sys.exit(main())
