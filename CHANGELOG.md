# 更新记录（CHANGELOG）

本文件记录 dev-expert（编程专家.Skill）对外可见的变更；版本号以 `SKILL.md` frontmatter 为唯一来源，条目按版本倒序。

## 2.2.6 — 2026-11-28

### 修复

- `precheck_on_write` / `errors_dup_guard` / `errors_recall_guard`：内容键改为并集（新增 `new_string` / `newText` 等），修「Edit 类宿主只给 `new_string` 时取不到内容 ⇒ 整层写入前检查静默放行」。
- `plan_quality_guard`：片段写改按「合并后全文」判定（`old_string` 可定位则替换，否则取磁盘当前内容），修「勾选一条步骤 / 改一行正文被误判为缺核心节」；目标文件不存在时不再报「缺核心节」误导真因。
- `err_entry_guard`：`type` / `category` / `quality` / `utility` 值域与「决策失败型三栏」改为「新建全检、编辑只检本次片段写到的键」，修存量条目（如 `category: 其他` 无括注）连改正文都被拒的锁死问题。
- `plan_guard`：`Plan` / `plan` 目录名大小写不敏感（修大小写敏感盘上门禁静默失效）；拦截提示改为指出实际目录与计划数，不再只给泛化文案。
- `hooks.json`：4 条命令类 matcher 追加 `PowerShell`，Windows 宿主下 `cmd_hygiene_guard` / `capture_learning` / `step_ref_guard` / `measure_advisor` 恢复触发。

### 文档与打包

- `hooks/`、`scripts/` 下 45 个 `.py` 增加版权 / 许可头（`SPDX-License-Identifier: GPL-3.0-or-later`），正文与行尾零改动。
- `README.md` 平台表补「Windows PowerShell 家族」行并补 `PowerShell` 入并集示例；`references/routing.md` 补 `plan_guard` 与档位豁免的边界条（档位豁免只免三池）。

### 复审修复（多代理只读审核后实测复现）

- `init_deploy.py`：`--copy-to-project` 复制清单补运行时依赖（`ledger_common.py` / `step_ref_check.py`）——此前只复制 28 个注册脚本，部署副本全部 `ModuleNotFoundError`，而 `verify_config` 只验存在 ⇒ 校验仍显示通过（假绿）。
- `plan_quality_guard`：缺节判定改走标题结构解析，修「正文写一句『需含 ## 目标 / ## 步骤 / ## 验证方式』即可让空壳 plan 过闸」。
- `cms_risk_check`：块注释剥离改走 `ledger_common.strip_block_comments` 单源，修「注释掉的示例代码（如 `include($_GET['page'])`）被报 CMS 高危」。
- `success_entry_guard`：值域校验与 `err_entry_guard` 对齐（新建全检、编辑只检本次片段写到的键；编号占用编辑自身豁免），修存量 SUC 条目被锁死。
- `precheck_on_write`：调试残留提示改回传函数名（原回传正则源码 `var_\s*dump\s*\(`）；`capture_learning` 去掉裸 `assert` 子串误报（改 `AssertionError`）；`errors_dup_guard` / `errors_recall_guard` 内容键补 `text` / `newText` / `fileText`。
- 文档口径：`FAQ.md` 的 SQL 扩展名（13→14）与 Java 规则数（6→7）；`README.md` / `FAQ.md` 不再写死 selfcheck 输出段数（列全 `docs`/`version`/`hooks`/`silent`/`probe`/`contract`）；`SKILL.md` 成果门槛改为指向 `error-ledger.md` 真源，不再内联单条件。

## 2.2.2 — 2026-11-20

### 修复

- 版本说明漂移：`README.md` 维护段不再复制版本号（原写死 `2.2.0`，与 frontmatter 不一致），改为「以 frontmatter 为准」。
- 数量口径：`README.md` 明确 `hooks/` 目录 31 个 `.py` ＝ 28 个注册钩子 + 安装器 + 公共库 + 校验器，避免与「28 个钩子」误读为矛盾。
- 快照时效：质量自评基线由「当前 93/100」改为带日期的时点快照。

### 新增

- `selfcheck.py` 增加 `version-drift` 扫描：README/FAQ/SKILL 中任何与包版本不同的 `x.y.z` 都会报出行号（CHANGELOG 只校验最新条目）。
- `selfcheck.py` 增加 `probe` 探针：构造含调试残留 / `SELECT *` / 硬编码口令的临时文件，验证对应钩子确实命中；空载荷与畸形载荷必须 exit 0。用于发现「装了但被静默放过」。
- `README.md` 增「默认不生效的功能」表（hooks / 知识图谱 / 步骤号校验 / 领域自进化 / 记忆），标明启用方式与未启用影响。

## 2.2.1 — 2026-11-20

### 新增

- `scripts/selfcheck.py`：一条命令核对「钩子数 / 子技能数 / references 数 / 版本三处」并与文档声明比对；同时列出钩子在依赖缺失时的静默放行项（只读，不接入运行时）。

### 改进

- 文档可核对性：`README.md`、`FAQ.md` 增加版本行，与 `SKILL.md` 同源；数字口径以 `scripts/hooks.json`、子技能表、`references/` 目录为真源。
- 冷门场景示范：`README.md` 补「CMS 二开（PHP8 兼容）」与「跨会话续做」两个完整示例（输入 / 路径 / 产出 / 判据）。
- 异常处理可见性：静默放行不再只写在设计说明里，`selfcheck.py` 会列出具体项与依赖状态。
- 运行成本：`README.md` 「3 分钟上手」补轻量档提示，简单任务可显式跳过重流程。

## 2.2.0 — 2026-11-20

- 变更记录自本版本起建立，作为记录基线；此前的历史变更未逐条追溯。
