#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Copyright (C) 2026 智慧&半岛 · https://www.52yuer.cn
# SPDX-License-Identifier: GPL-3.0-or-later
# 本文件是 dev-expert（编程专家.Skill）的一部分：可依 GPL-3.0-or-later 再分发与修改，
# 但不提供任何担保；完整条款见包根 LICENSE.txt 或 https://www.gnu.org/licenses/。
"""PreToolUse hook (GLOBAL): 改核心目录前强制要求存在进行中 *_plan.md（对齐 规划门禁）。

- 对落在「核心/危险目录」的源码文件写操作拦截；tests/、Plan/、依赖/资源目录不拦。
- 拦截条件：目标在核心目录 且 其 workspace 的 Plan/ 下无任何状态为 规划中/进行中 的 *_plan.md。
- 放行条件（有意例外）：workspace 未建立 Plan/ 目录（无 Plan 体系）时自动放行，避免误伤不采用本工作流的项目。此行为与「强制规划」措辞一致——规划门禁面向已采用 Plan 体系的项目。
- 命中 exit 2 阻断，提示先建计划（Trivial Fix 通道见 轻量档快速通道，但核心目录改动仍强制规划）。

可配置（环境变量，分号分隔，未设置时用默认值）：
- PLAN_GUARD_CORE_DIRS：核心目录名集合，默认 src;app;lib;core;internal;system;engine
- PLAN_GUARD_EXCLUDE_DIRS：排除目录名集合，默认 tests;Plan;backup;vendor;node_modules;uploads;.codebuddy;dist;build;public;static;assets;test;__pycache__;.git
- PLAN_GUARD_TARGET_EXTS：拦截的文件扩展名，默认 .php;.js;.ts;.jsx;.tsx;.py;.java;.go;.vue

目录名大小写不敏感：`Plan/` 与 `plan/` 同等识别（大小写敏感盘上旧实现只认大写，
workspace 判定落空 ⇒ 门禁静默失效，与 plan_quality_guard 的 p.lower() 判定同源）。
开关即「有无 Plan 目录」与「计划状态」：未采用 Plan 体系的项目不放 `Plan/` 即全程放行，
已采用的项目把计划置为「已完成/已中止」即视为无在途任务——不另设 env/文件开关。

CMS 项目（如帝国CMS）需设置：
- PLAN_GUARD_CORE_DIRS=e/class;e/data;e/config;e/mods;e/member;e/template;e/admin
"""
import sys
import os
import re

_HOOKS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HOOKS_DIR)
import ledger_common as LC  # noqa: E402

def _split_env(name, default):
    """从环境变量读取分号分隔的集合，未设置时用默认值。

    目录名集合一律小写归一：调用方按 lowercased 路径段比较，
    含大写的条目（默认集的 `Plan`）会永远匹配不上（豁免静默失效）。
    """
    val = os.environ.get(name, "")
    if not val.strip():
        return {d.lower() for d in default}
    return set(p.strip().lower() for p in val.split(";") if p.strip())

# 核心目录：可通过 PLAN_GUARD_CORE_DIRS 配置；默认为通用源码根目录
CORE_DIRS = _split_env(
    "PLAN_GUARD_CORE_DIRS",
    {"src", "app", "lib", "core", "internal", "system", "engine"},
)
# 排除目录：可通过 PLAN_GUARD_EXCLUDE_DIRS 配置；默认为通用排除集合
EXCLUDE_DIRS = _split_env(
    "PLAN_GUARD_EXCLUDE_DIRS",
    {
        "tests", "test", "Plan", "backup", "vendor", "node_modules",
        "uploads", ".codebuddy", "dist", "build", "public",
        "static", "assets", "__pycache__", ".git",
    },
)
# 拦截的扩展名：可通过 PLAN_GUARD_TARGET_EXTS 配置
TARGET_EXTS = _split_env(
    "PLAN_GUARD_TARGET_EXTS",
    {".php", ".js", ".ts", ".jsx", ".tsx", ".py", ".java", ".go", ".vue"},
)

# 状态标题行：兼容两种写法，与 handoff_snapshot.py 判定统一。
#   ①「## 状态」独占一行、状态值写在下一行（规划门禁 canonical 模板）
#   ②「## 状态: 进行中」状态值同行带在冒号后（delivery-assurance.md 写法）
# 不再用严格正则锚定行尾，避免漏匹配「同行带值」格式导致误拦。

PLAN_DIR_NAME = "plan"          # 目录名，比较时统一 lower（Plan / plan 同等）


def _plan_dir(parent):
    """返回 parent 下名为 `Plan`/`plan` 的目录真实路径；无则 None。

    大小写不敏感：Linux/macOS 上目录名为 `plan` 时，旧实现 `isdir(parent/"Plan")`
    恒为 False ⇒ workspace 判空 ⇒ 直接放行，门禁静默失效。此处按 `name.lower()`
    比对，与 `plan_quality_guard.py` 的目录段判定同源。
    """
    try:
        names = os.listdir(parent)
    except OSError:
        return None
    for name in names:
        p = os.path.join(parent, name)
        if name.lower() == PLAN_DIR_NAME and os.path.isdir(p):
            return p
    return None


def find_workspace(path):
    """向上找含 Plan/plan 子目录的祖先目录作为 workspace。"""
    d = os.path.dirname(path)
    while True:
        if _plan_dir(d):
            return d
        nd = os.path.dirname(d)
        if nd == d:
            return None
        d = nd


def has_active_plan(workspace):
    """Plan/*.md 中存在状态为 规划中/进行中 的计划即视为激活。

    状态值可落在「## 状态」同行（## 状态: 进行中）或下一行（规划门禁 canonical 模板），
    两种写法均识别，与 handoff_snapshot.py 的 startswith("## 状态") 判定保持一致。
    """
    plan_dir = _plan_dir(workspace)
    if not plan_dir:
        return False
    try:
        names = sorted(os.listdir(plan_dir))
    except OSError:
        return False
    for fn in names:
        if not fn.endswith("_plan.md"):
            continue
        p = os.path.join(plan_dir, fn)
        try:
            with open(p, encoding="utf-8", errors="ignore") as f:
                lines = f.read().splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines):
            stripped = line.strip()
            if not stripped.startswith("## 状态"):
                continue
            # 状态值只取两个位置：同行冒号后、标题后首个非空行。禁在整段里搜措辞——
            # 已完结计划附近正文含「…无进行中事项」会被误判为激活 ⇒ 门禁被绕过。
            same = stripped.split(":", 1)[1] if ":" in stripped else ""
            if re.search(r'(规划中|进行中)', same):
                return True
            for j in range(i + 1, min(i + 4, len(lines))):
                nxt = lines[j].strip()
                if not nxt:
                    continue  # 标题与值之间允许空行
                if nxt.startswith("## "):
                    break  # 首个非空行已是下一标题：本段无状态值
                return bool(re.search(r'(规划中|进行中)', nxt))
            break
    return False


def main():
    LC.fix_stdio()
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
    ext = os.path.splitext(path)[1].lower()
    if ext not in TARGET_EXTS:
        return 0

    workspace = find_workspace(path)
    if workspace is None:
        return 0  # 无 Plan 体系则不拦

    # 核心/排除一律相对 workspace 判定：项目根同名（app/src/Plan）不再误判
    rel = os.path.relpath(path, workspace).replace("\\", "/").lower()
    parts = rel.split("/")[:-1]
    exclude_lc = {d.lower() for d in EXCLUDE_DIRS}
    if any(part in exclude_lc for part in parts):
        return 0
    core_lc = {d.lower() for d in CORE_DIRS}
    if not any(part in core_lc for part in parts):
        return 0

    if has_active_plan(workspace):
        return 0

    plan_dir = _plan_dir(workspace) or os.path.join(workspace, "Plan")
    try:
        plans = [fn for fn in os.listdir(plan_dir) if fn.endswith("_plan.md")]
    except OSError:
        plans = []
    print("[PLAN-GUARD] 拦截：改动核心目录前须先存在进行中的 *_plan.md（规划门禁）")
    print("目标: %s" % path)
    if plans:
        print("已找到 %s（%d 个 *_plan.md），但状态都不是「规划中/进行中」。" % (plan_dir, len(plans)))
    else:
        print("已找到 %s，但其中没有任何 *_plan.md。" % plan_dir)
    print("请在该目录下新建或恢复状态为「规划中/进行中」的计划后再改。")
    return 2  # 阻断


if __name__ == "__main__":
    sys.exit(main())
