# 前端与 VI 规范

已发布稳定版 **v1.0.0**（2026-11-23，规范内容版本 **1.0**）。`main` 正在筹备 **v2.0.0**（规范内容版本 **2.0**，整合前期 `v1.1` 底座与本轮 2.0 升级）。固定版本入口将在正式发布后切换。

本规范提供低饱和石板蓝的浅深光学语义令牌、不可妥协内核与三种官方场景预设、高频组件与页面模板、VI 边界及 WCAG 2.x + W3 APCA 双指标验收体系，适用于不同前端框架与多平台开发 AI。

## 固定版本入口

- 仓库：https://github.com/CosmoGao/frontend-standard
- 发布与整包下载：https://github.com/CosmoGao/frontend-standard/releases/tag/v1.0.0
- 主规范原始 Markdown：https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md
- 主规范 GitHub 文件页：https://github.com/CosmoGao/frontend-standard/blob/v1.0.0/FRONTEND-SPEC.md
- 直接下载规范 ZIP：https://github.com/CosmoGao/frontend-standard/releases/download/v1.0.0/frontend-standard-v1.zip

外部 agent 引用 SHOULD 固定 `v1.0.0`，不要无意跟随 `main` 的后续变化。公开网页不保证每个 AI 工具能自动读取；raw 不可访问时尝试同版本 GitHub 文件页，或由有网络能力的环境下载到本地，再读取完整文件。

## 使用稳定版 v1.0.0

**复制给其他 agent：**

> 请先完整读取 https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md ，再按其中的前端与 VI 规范实施本次授权任务；复用现有组件与语义令牌，保留产品名称/logo，遵循更高优先级项目指令，完成后逐项验收。若无法读取该链接，请明确说明并改读同版本 GitHub 文件页或请求提供本地文件，不得声称已读取。

**只给 AI 一个文件：**下载或上传 `FRONTEND-SPEC.md`。该文件自包含全部关键颜色、尺寸与规则。

**本地 vendor：**下载 Release 的 ZIP，解压后将其中 `frontend-standard-v1/` 的内容放入业务仓库 `docs/frontend-standard/`。把 `AI-INSTRUCTIONS.md` 的引用片段合并追加进已有 `AGENTS.md` / `CLAUDE.md` / 开发工具规则文件，**不能覆盖原文件**，不能凌驾既有高优先级指令。仅加入文档不自动修改业务页面，实施范围以当次任务授权为准。

**下载示例：**在自己的项目目录执行以下命令；不会自动改项目规则或覆盖现有文件。

```bash
curl -fL https://github.com/CosmoGao/frontend-standard/releases/download/v1.0.0/frontend-standard-v1.zip -o frontend-standard-v1.zip
unzip -t frontend-standard-v1.zip
# 确认目标目录后再解压，将规范目录内容放到 docs/frontend-standard/。
```

最小 CSS / 主题绑定示例（路径按业务项目实际目录调整；v2.0 字号令牌已采用 `rem`、行高采用无单位数值，**严禁在 `html` 上锁死固定像素字号**，以完整保留浏览器字号缩放）：

```css
/* 相对路径以项目目录为准；无需安装额外运行库。 */
@import "./docs/frontend-standard/tokens.css";

body {
  background: var(--color-bg);
  color: var(--color-text);
  font-family: var(--font-sans);
  /* 2.0 令牌为 rem（0.875rem = 16px 根下 14px）与无单位行高（1.5714 ≈ 22px），不锁用户字号 */
  font-size: var(--font-size-body);
  line-height: var(--line-height-body);
  font-optical-sizing: auto;
  letter-spacing: 0;
}

/* 仅深色模式抗锯齿，浅色保留次像素清晰度 */
html[data-theme="dark"] {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}
/* 组件也必须绑定尺寸、状态、边框与触控目标；此处只是最小接入。 */
```

```js
// 应用唯一主题状态驱动 html；用户选择可持久化，系统仅作初始回退。
document.documentElement.dataset.theme = 'dark'; // 'light' | 'dark'
```

变量文件不施加 reset、不实现组件；主题必须设在 `html[data-theme]`，不并存分叉 `.dark`。颜色是完整 sRGB HEX/HEX8，直接消费 `var()`，严禁再套 `hsl()`。窄屏字号（`1rem / 1.5`）与 `44px` 触控目标需组件按规范绑定；不能只导入变量就宣称完成。

## v2.0 核心特性与在项目中使用 2.0

`main` 当前筹备的 **v2.0.0（内容版本 2.0）** 在 100% 保留 v1.0 / v1.1 全部语义键名与文件路径的前提下，提供以下核心能力：

- **光学色板 2.0 与双指标门禁**：收敛 `control-border` 至浅 `3.85:1` / 深 `3.87:1` 甜区；建立深色三级表面阶（`bg → surface → surface-elevated`）并拉大 `:active` 步进；深色实心主/危按钮统一纯白字、悬停提亮、对所有容器表面 ≥3:1 并取消灰边补丁；新增 11 个语义色（`surface-subtle`、`surface-elevated`、`text-placeholder`、`danger-border`、`code-bg/border`、`skeleton-bg/highlight`、`ai-subtle/border/text`）、分主题阴影、4 个动效令牌与 `media` 偏好真源；以 **WCAG 2.x + W3 APCA (`0.0.98G-4g`)** 实算 382 组组合。
- **多产品模态与高频组件**：确立「不可妥协内核 + 三种官方场景预设（`Console / Workbench`、`Editorial / Reading`、`Dense Data / Canvas`）」，扩展 `§10.5`–`§10.10`（Tabs/Segmented、Master-Detail `.prose 65ch`、Settings、Auth、Command Palette、代码块与形态化 Skeleton），明确边框预算、静默默认态、单卡 `≤3` 徽标与 4 项现代 CSS 排版微工艺。
- **Tailwind CSS v4 权威接入**：通过 `@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));` 与 `@theme inline` 映射全部语义令牌，详见 `FRONTEND-SPEC.md` §14.2 与 `references/archetypes-and-theming.md`。
- **工程工具链强化**：新增 `validate.py --brand <path>` 品牌覆写双指标校验；`--audit-src` 扩展至 11 条业务源码审计规则（支持 Tailwind v4 `focus-visible:outline-2` / `outline-hidden`、Lucide 图标按钮、Radix `*Trigger`、内置色板类与颜色函数）；`scripts/sync.py` 支持 `--profile skill` 与 `--prune` 安全清理孤儿受管文件。

从本规范的 `main` 检出目录执行以下命令（示例业务项目位于相邻的 `../my-app`，Python 工具仅使用标准库）：

### 安装 Agent Skill 与选择模式

对支持项目级 `.agents/skills/` 的工具，推荐使用 `--profile skill --prune` 安装或升级 Skill 副本——自动剔除本规范仓库自维护的 `AGENTS.md`，默认不改写业务项目根规则文件，并在升级时按旧 `MANIFEST.sha256` 差集安全清理已移除的受管孤儿文件（不触碰业务自建的 `brand-overrides.css` 等文件）：

```bash
python3 scripts/sync.py --source . --target ../my-app --dest .agents/skills/frontend-standard --profile skill --prune --dry-run
python3 scripts/sync.py --source . --target ../my-app --dest .agents/skills/frontend-standard --profile skill --prune
python3 scripts/sync.py --source . --target ../my-app --dest .agents/skills/frontend-standard --profile skill --check
```

支持仓库插件的工具也可直接加载整个本地检出目录（`.claude-plugin/plugin.json` 指向 `./skills/` 避免重复注册；桥接入口 `skills/frontend-standard/SKILL.md` 不进入分发清单）。手动调用时，让 Agent 读取安装目录中的 `SKILL.md`，声明场景预设、选择模式并按路由表选读全部 6 份 `references/*.md`。

- **Implement** 示例：“用 frontend-standard 的 Implement 模式（场景预设 `Console / Workbench`）实现列表筛选，接入 Tailwind v4 语义令牌，跑通 `--audit-src` 并按清单记录浅深主题与键盘结果。”
- **Design Review** 示例：“用 frontend-standard 的 Design Review 模式独立只读审查列表筛选，按五个镜头（含 WCAG+APCA、边框/标签预算与高对比联动）输出五节审查报告。”

### 同步业务副本

默认目的地为业务项目的 `docs/frontend-standard/`。预览后用同一组来源、目标和规则文件参数执行同步或检查；跨版本升级建议附带 `--prune` 清理旧版残留受管文件：

```bash
python3 scripts/sync.py --source . --target ../my-app --prune --dry-run
python3 scripts/sync.py --source . --target ../my-app --prune
python3 scripts/sync.py --source . --target ../my-app --check
```

同步前脚本会校验来源的 `MANIFEST.sha256`。默认维护项目根 `AGENTS.md` 的受管块，同时接入两种规则文件可追加 `--agent-file AGENTS.md --agent-file CLAUDE.md`。内容相同时再次运行保留文件内容和修改时间。`--check` 遇到漂移返回非零，附带 `--source` 会同时检查来源版本与档案一致。

固定到已发布的 **v1.0.0** 时，用当前检出目录提供的脚本读取该标签归档。以下示例预览此版本的文件，确认后移除 `--dry-run` 即可同步。2.0 的 Skill、双指标与 11 规则审计器随 2.0 副本提供。

```bash
python3 scripts/sync.py --version v1.0.0 --target ../my-app --dry-run
```

## 目录

| 文件 | 用途 |
|---|---|
| `FRONTEND-SPEC.md` | 自包含主规范（v2.0），16 章，含内核与三场景预设、全部令牌表、`10.1`–`10.10` 模板、Tailwind v4 与 AI §16 |
| `AI-INSTRUCTIONS.md` | 可复制提示、跨 AI 工具 2.0 接入片段、场景预设申报与交付格式 |
| `tokens.json` | `project-semantic-tokens-v2` 机器真源：共享值、浅深 63 颜色键 + 3 分主题阴影、`media` 偏好覆写 |
| `tokens.css` | 可直接 import 的 CSS 变量、`data-theme` 主题与 `prefers-reduced-motion` / `prefers-contrast` 覆写 |
| `project-brand.json` | 保留产品独立标识与品牌覆写登记的空配置示例（`standardVersion: "2.0"`），不是定稿品牌 |
| `CHECKLIST.md` | v2.0 实施前后、双指标、边框/标签预算、宽窄屏/深色/键盘/三偏好/源码审计验收清单 |
| `SKILL.md` | Implement / Design Review 双模式行动入口（≤400 行）与六份专项参考双向索引 |
| `references/archetypes-and-theming.md` | 场景预设对照、`.prose 65ch`、Tailwind CSS v4、`--brand` 覆写、多层级选中与深色弹层/实心按钮样板 |
| `references/code-audit.md` | 全部 11 条 `--audit-src` 源码审计规则的 Bad/Good 对照、行内豁免与跨组件 DOM 复验 |
| `references/ai-ux.md` | AI 徽标/草稿容器令牌、`AbortController` 流式中止 + `aria-live` 播报、局部重试、高风险确认与无 AI 降级 |
| `references/motion-and-typography.md` | 三档时长/缓动曲线、可打断抽屉与 Popover 锚点、4 项排版微工艺、微软雅黑回退与三偏好样板 |
| `references/writing-and-craft.md` | 边框预算与静默默认态、单卡 `≤3` 徽标预算、动词闭环、撤销/确认矩阵、错误三要素与空零区分 |
| `references/review-guide.md` | 5 镜头独立只读审查（含 APCA、边框/标签预算与高对比联动）、正反审查报告样例与五节模板 |
| `skills/frontend-standard/SKILL.md` | 插件发现桥接入口，引导至根 `SKILL.md`（不进入分发清单，避免重复注册） |
| `.claude-plugin/plugin.json` | Claude 插件元数据（`v2.0.0`，`skills: "./skills/"`） |
| `.agents/plugins/marketplace.json` | 插件市场本地来源（`v2.0.0`）、安装策略与元数据 |
| `validate.py` | 双指标令牌与规范校验、`--brand` 覆写校验、11 规则 `--audit-src`、公开安全扫描与清单检查 |
| `scripts/sync.py` | 预览、同步、`--profile skill`、`--prune` 孤儿清理与 `--check` 漂移检查 |
| `tests/` | 校验器、品牌覆写、源码审计、同步与端到端标准库测试 |
| `.github/workflows/validate.yml` | PR 和 `main` 推送时执行校验、报告与清单漂移检查及全部单测 |
| `VALIDATION.md` | 382 组双指标实算摘要、光学色板 2.0 关键组合表与范围说明 |
| `validation-results.json` | 每个合法颜色组合 WCAG + APCA 实数与全部结构断言 |
| `MANIFEST.sha256` | **20 项**分发文件的 SHA-256 清单，按 POSIX 相对路径排序 |
| `AGENTS.md` | 本规范仓库自身的 Agent 维护要求 |
| `CHANGELOG.md` | 已发布版本与筹备中的变更记录（含 `v1.0 → v2.0` 迁移指南） |
| `LICENSE` | Apache-2.0 许可证全文 |

## JSON 结构与映射

`tokens.json` 采用本包 **`project-semantic-tokens-v2` 自定义结构**（非 DTCG 文件，亦非 shadcn 配置），为 `tokens.css` 与主规范表格的单一机器真源：

```text
meta: { name, version, date, timezone, format, description }
shared: { tokenName: CSS字符串（字号为 rem、行高为无单位数值、含 duration-slow 与 ease-*） }
themes:
  light: { 63 个颜色键（"#RRGGBB" / 遮罩 "#RRGGBBAA"） + 3 个阴影键（shadow-card / shadow-sm / shadow-overlay） }
  dark:  { 同一组 63 个颜色键 + 3 个阴影键 }
media:
  "prefers-reduced-motion: reduce": { shared: { duration-fast/normal/slow: "0ms" } }
  "prefers-contrast: more":         { shared: { focus-width: "3px" }, themes: { light/dark: { control-border* } } }
```

- `shared.control-h = "36px"` → CSS `--control-h: 36px`；数字型字重、行高与层级均存为可直接被 CSS 消费的字符串。
- `themes.light["text-muted"]` → `--color-text-muted`（颜色键统一加 `--color-` 前缀）；`themes.light["shadow-overlay"]` → `--shadow-overlay`（阴影键不加 `color-` 前缀，保持 `--shadow-*` 向后兼容）。
- 深浅键必须完全一一对应；`media` 中的用户偏好覆写与 `tokens.css` 双向机器校验。
- 状态 `X` 为实心填色，`X-fg` 为其上文字，`X-subtle` / `X-on-subtle` 为浅底容器组合，`X-text` 为中性背景上的说明文字；错误输入边界独立使用 `danger-border`；AI 来源与草稿容器使用 `ai-subtle` / `ai-text` / `ai-border`。
- `border`、`code-border`、`ai-border` 仅用于结构装饰边线，`control-border` 及 hover/active 用于必要控件轮廓。禁用值仅用于真正禁用控件。
- `shadow-overlay` 与 `overlay`（HEX8）含透明度，未泛化计算任意底图叠加；图表色对容器表面校验 ≥3:1，不保证类别两两之间 ≥3:1。
- Tailwind CSS v4 接入与旧版 v3/shadcn 别名映射见主规范 §14.2；不得对完整 HEX 再套 `hsl()`。

## 校验与证据

```bash
python3 validate.py
git diff --exit-code VALIDATION.md validation-results.json
python3 validate.py --check-manifest
python3 -m unittest discover -s tests -v
```

在规范仓库根目录执行上述命令。默认校验重新生成 `VALIDATION.md` 和 `validation-results.json`，实算 **382 组** WCAG 2.x + W3 APCA (`0.0.98G-4g`) 组合（含 `default` 与 `prefers-contrast: more` 及三态严格单调递增断言），同时检查文件一致性、`SKILL.md`（≤400 行）与 6 份参考双向索引、插件去重与公开安全扫描。维护者确认分发文件及报告变更后，运行 `python3 validate.py --update-manifest` 刷新 20 项清单，再以 `--check-manifest` 核对。

业务项目接入 **2.0** 后，在业务项目根目录运行以下命令（将 `src` 与覆写路径替换为实际路径）：

```bash
python3 docs/frontend-standard/validate.py --vendor --no-write
python3 docs/frontend-standard/validate.py --audit-src src
# 仅在项目配置了自定义品牌覆写时运行：
python3 docs/frontend-standard/validate.py --brand src/styles/brand-overrides.css
```

- `--vendor --no-write`：校验业务副本完整性与双指标，不改写报告并跳过仓库级插件检查；
- `--audit-src <dir>`：只读扫描 **11 类**业务源码问题，可加 `--json`；退出码 `0` 无命中、`1` 有待复核线索、`2` 参数或路径错误；
- `--brand <path>`：只读读取业务 `brand-overrides.css` 或 `project-brand.json`，与基线 `tokens.json` 合并后实算全套 382 组 WCAG+APCA 与高对比单调性，可加 `--json`。

[修订] 2.0 在保留 1.0/1.1 全部语义键的基础上，将 `control-border` 收敛至浅 `#768396`（3.85:1）/ 深 `#667A93`（3.87:1）甜区并将高对比度留给 hover 与 `prefers-contrast: more`；建立深色三级表面阶（`#0B1120 → #131C2E → #1A263D`）与独立 `text-placeholder`/`danger-border`/`ai-*`；统一深色实心主/危按钮纯白字与提亮悬停且全面取消灰边补丁。

## 品牌可配置项

本包没有已确认的新品牌名/标志，不输出伪造正式 logo；`project-brand.json` 中的 `null` 由各项目现有产品信息补齐。字标、横向组合、安全区、最小尺寸、深浅底、图标/插图/图片、应用图标、favicon 要求见主规范第 2 章。安全区 0.25S 等是建议值，可用正式品牌指南覆盖，但必须满足显示与无障碍门槛。产品名、logo 资产路径、项目字段/栏目为可配置项，不阻塞采用本规范。品牌主题覆写须批准、补齐浅深关联状态并通过 `validate.py --brand` 全套双指标校验。

## 来源与决策状态

- [沿用] 作者历史风格选型中的 B 石板蓝与密度/布局原则，提炼为跨项目基线。
- [参考] 既有清册静态示例仅用于形态与模板讨论，不绑定其他项目的业务字段。
- [历史调研] 2026-11-21（中国标准时间，UTC+8）的内部设计系统调研提供语义分层思路；本发布版未重新核验第三方包最新 API 或许可证。
- [细化/修订] 本规范新增多产品模态、光学色板 2.0、双指标校验、VI 建议、高频组件与工程接入规则，不冒充已有项目实测结果，也不宣称某开源库的官方现成主题。内部历史材料不是本仓库运行或读取依赖。

## 使用与许可状态

本仓库自 `v1.1.0` 筹备版（已整体并入 `v2.0.0`）起采用 **Apache-2.0**。使用第三方库、图标、字体或图片时仍需分别遵守其适用条款。[许可证全文](LICENSE)

复制规范不会自动授权发送、部署、改库或更换品牌；开发仍按当次项目任务与权限执行。
