# 更新记录

## Unreleased（v2.0.0 筹备）

> 说明：前期 `v1.1.0` 筹备内容（Apache-2.0 许可、AI 交互 §16、动效与三种用户偏好、初始 Skill / 源码审计 / 同步工具底座）不再单独发版，已**整体并入本 `v2.0.0`（规范内容版本 2.0）**统一推进与验收。

### 相对 v1.0.0 的全部升级要点

- **许可与多工具分发**　引入标准 `Apache-2.0` 许可证。重写高信噪比 `SKILL.md`（双模式行动入口、优先级仲裁、不可妥协内核、场景预设选择树、Implement/Design Review 闭环流程，门禁收紧为 `≤400` 行）并与全部 **6 份 `references/*.md`** 保持 100% 双向索引。`.claude-plugin/plugin.json`（`v2.0.0`）将 `skills` 指向 `./skills/` 消除插件重复注册，`.agents/plugins/marketplace.json` 同步升至 `v2.0.0`，桥接入口 `skills/frontend-standard/SKILL.md` 与根 `SKILL.md` 保持 frontmatter 严格同步且不进入分发清单。
- **光学色板 2.0 与 `tokens.json` v2 单一真源**　100% 保留 v1.0 全部 52 个既有颜色键与全部共享键语义零破坏；新增 11 个语义颜色键（`surface-subtle`、`surface-elevated`、`text-placeholder`、`danger-border`、`code-bg`、`code-border`、`skeleton-bg`、`skeleton-highlight`、`ai-subtle`、`ai-border`、`ai-text`，共 63 色）；将 `control-border` 收敛至浅 `3.85:1` / 深 `3.87:1` 精致甜区；建立深色三级表面阶（`#0B1120 → #131C2E → #1A263D`）并拉大 `surface-hover → surface-active` 步进；深色实心主/危/成功/信息按钮统一纯白字与提亮悬停且对 `surface`/`surface-elevated` 均满足 ≥3:1，**取消灰边补丁**；阴影（`shadow-card`/`shadow-sm`/`shadow-overlay`）迁入分主题层，新增 `duration-slow` 与 `ease-out`/`ease-in`/`ease-standard`、`media` 用户偏好真源（`prefers-reduced-motion: reduce` 三档时长归零与 `prefers-contrast: more` 三态严格递增）；修正 `font-mono` 顺序并将字号/行高升级为 `rem` 与无单位数值。
- **WCAG 2.x + W3 APCA 双指标引擎与 `--brand` 校验**　`validate.py` 升级为纯标准库 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标引擎（正文 `|Lc| ≥ 75`、次要/链接/按钮/状态/AI 徽标 `|Lc| ≥ 60`、占位符 `|Lc| ≥ 45`），实算 **382 组**组合（含 `prefers-contrast: more` 高对比三态单调递增断言）；新增 `python3 validate.py --brand <path>` 只读校验自定义 `brand-overrides.css` 或 `project-brand.json`。
- **多产品模态架构、品味防线与高频组件（`FRONTEND-SPEC.md` 2.0 / `CHECKLIST.md` 2.0）**　确立「不可妥协内核 + 三种官方场景预设（`Console / Workbench`、`Editorial / Reading`、`Dense Data / Canvas`）」；保留 `§10.1`–`§10.4` 并新增 `§10.5`–`§10.10`（Tabs/Segmented Control、Master-Detail `.prose 65ch` 分栏阅读、Settings、Auth、Command Palette、代码块与形态化 Skeleton）；补齐边框预算与静默默认态（禁止套娃盒与 `ghost` 悬停实线框）、单卡 `≤3` 徽标与 `12px` 边界、单行导航 vs 多层级列表/卡片四层选中态、4 项现代 CSS 排版微工艺与 Windows 微软雅黑 `500` 回退、跨流程动词闭环、撤销/确认决策矩阵、无信息增量装饰裁减、AI Native §16 及 Tailwind CSS v4 `@custom-variant dark` + `@theme inline` 权威接入指南。
- **高含金量 6 份工程参考（`references/*.md`）**　新增 `references/archetypes-and-theming.md`，并全面重构 `code-audit.md`、`ai-ux.md`、`motion-and-typography.md`、`writing-and-craft.md`、`review-guide.md`，提供 Bad vs Good 正反代码对照、可复制工程样板与五节审查报告范式。
- **源码审计清零、运维同步强化与自动化门禁**　`validate.py --audit-src` 扩展至 **11 条规则**（新增 `raw-color-function` 与 `tailwind-palette-color`，支持 Tailwind v4 `focus-visible:outline-2`/`outline-hidden`、Lucide 自闭合单图标按钮、Radix `*Trigger`、`placeholder:.../50` 与 `var(--border)`）；公开安全扫描补齐 `.ts.net` / `.home.arpa` 与 CGNAT `100.64.0.0/10`；`scripts/sync.py` 新增 `--profile skill`（剔除仓库自维护 `AGENTS.md` 且默认不改写宿主规则文件）与 `--prune`（按旧清单差集安全清理受管孤儿文件并支持原子回滚）；`MANIFEST.sha256` 扩至 **20 项**，配套全量标准库单测与 GitHub Actions CI 门禁。

### v1.0 → v2.0 迁移指南

从 `v1.0.0` 升级至 `v2.0.0` 时，**所有既有的 52 个颜色变量名与全部共享变量名均 100% 保留**，不会因变量改名破坏编译，按以下 6 步平滑迁移即可：

1. **同步 2.0 分发文件**：从规范仓库运行 `python3 scripts/sync.py --source . --target <项目路径> --prune`（Skill 目录使用 `--dest .agents/skills/frontend-standard --profile skill --prune`），再运行 `python3 docs/frontend-standard/validate.py --vendor --no-write` 确认副本自洽。
2. **检查字号 `rem` 与阴影变量**：2.0 将 `--font-size-*` 改为 16px 根下等值 `rem`、`--line-height-*` 改为无单位数值——若项目曾把 `html { font-size: 14px }` 或 `10px` 锁死，请移除该锁定，避免整体字号意外缩小；`--shadow-card` / `--shadow-overlay` 名称不变，但已分主题提供，无需再手写深色阴影覆盖。
3. **移除深色实心按钮的灰边补丁**：2.0 深色 `primary`（`#2866EC`）与 `danger`（`#D23136`）在所有容器表面上已直接满足 ≥3:1，请移除为适配 1.0 而给深色实心主/危按钮套上的 `border: 1px solid var(--color-control-border)` 补丁，深色可按需加 `box-shadow: inset 0 1px 0 #FFFFFF24`。
4. **启用新增语义令牌**：
   - 占位文字由 `var(--color-text-muted)` 切为独立不透明 `var(--color-text-placeholder)`（保持 `opacity: 1`）；
   - 错误输入框边界由 `var(--color-danger-text)` / `var(--color-danger)` 切为独立 `var(--color-danger-border)`；
   - 弹层/抽屉/菜单表面切为 `var(--color-surface-elevated)` + `var(--shadow-overlay)`，下沉凹槽/表头切为 `var(--color-surface-subtle)`；
   - 代码块、骨架屏与 AI 生成区域分别切为 `code-*`、`skeleton-*` 与 `ai-*`。
5. **对接 Tailwind CSS v4 与品牌覆写校验**：Tailwind v4 项目按 `FRONTEND-SPEC.md` §14.2 添加 `@custom-variant dark` 与 `@theme inline`；旧 shadcn 模板务必清除 `hsl(var(--...))`。有自定义品牌色的项目集中写入 `brand-overrides.css` 并运行 `python3 docs/frontend-standard/validate.py --brand <path>` 通过 382 组双指标校验。
6. **源码清零与复验**：运行 `python3 docs/frontend-standard/validate.py --audit-src <src>` 清零 11 类命中，更新 `project-brand.json` 的 `standardVersion` 为 `"2.0"`，最后对照 `CHECKLIST.md` 2.0 复验多层级选中、边框/徽标预算与三种用户偏好叠加。

## v1.0.0 — 2026-11-23（Asia/Shanghai，UTC+8）

首次公开发布，规范内容版本为 1.0。

- 发布低饱和石板蓝浅深主题、语义 JSON/CSS token 与可复用前端规则。
- 包含 VI 插槽、字标/标志用法、图标/图片、图表及品牌覆盖边界；不强制产品改名或共用logo。
- 明确按钮/表单/表格/弹层状态、固定应用壳、单一主内容滚动、响应式与验收要求。
- 分离装饰 border 与 control-border，补全交互状态并提供颜色对比度脚本。
- 提供固定版本 URL、本地 vendor 接入和跨 AI 指令片段。
- 发布前移除内部材料链接与环境绝对路径；保留历史决策的一般说明。
- 未指定开源许可证；公开可见不代表额外许可授权。
