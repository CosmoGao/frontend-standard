# 给开发 AI 的接入指令

本指令适用于 `main` 上的前端与 VI 规范 **2.0**（v2.0.0 筹备中，整合前期 1.1 底座与本轮 2.0 升级），许可见 [Apache-2.0](LICENSE)。项目若固定使用已发布的 v1.0.0，请读取下列同版本文件，按规范 1.0 执行。

## 获取方式 A：已发布的 v1.0.0 固定版本 URL

先完整读取主规范：
https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md

如需完整包，再读取同版本 `AI-INSTRUCTIONS.md`、`CHECKLIST.md`、`tokens.json` 与 `tokens.css`。不要假定某个工具会自动追随 README 或链接；应明确读取每个需要的文件。

可复制给 agent：

> 请先完整读取 https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md ，再按其规范进行本次授权的前端开发；保留现有产品名称与logo，复用组件、使用语义令牌并完成浅深/宽窄屏/键盘验收。遵循更高优先级项目指令，冲突需报告，不擅自覆盖。如果无法读取 raw 链接，请尝试 https://github.com/CosmoGao/frontend-standard/blob/v1.0.0/FRONTEND-SPEC.md ，或明确请求提供下载后的本地文件；不得声称已读取不可访问的内容。

URL 可达性取决于 agent 工具权限和网络，不保证自动获取。固定版本整包：
https://github.com/CosmoGao/frontend-standard/releases/download/v1.0.0/frontend-standard-v1.zip

## 获取方式 B：本地 vendor 或单文件（2.0）

采用 2.0 时，在已检出的规范仓库内运行以下命令。`../my-app` 表示业务项目。脚本先校验来源 20 项 `MANIFEST.sha256`，将分发文件同步到业务项目的 `docs/frontend-standard/`，按需安全清理旧版孤儿受管文件（`--prune` 不触碰 `brand-overrides.css` 等业务自建文件），并为规则入口生成指向同一份规范的受管块：

```bash
python3 scripts/sync.py --source . --target ../my-app --prune --agent-file AGENTS.md --agent-file CLAUDE.md
```

预览时加 `--dry-run`，业务 CI 检查时用同一命令去掉 `--prune` 并改加 `--check`。只维护 `AGENTS.md` 时可省略 `--agent-file`。首次接入会在已有规则末尾追加受管块，后续仅更新 `<!-- frontend-standard:begin -->` 与 `<!-- frontend-standard:end -->` 之间的内容，边界外原文逐字节保留，重复同步相同版本零改动。边界缺失一端、重复或顺序错误时，先修复边界再同步。

若只能提供单个文件，上传所选版本的 `FRONTEND-SPEC.md` 并注明版本即可。

## 获取方式 C：安装并调用 2.0 Agent Skill

对支持 `.agents/skills/` 的项目，使用 `--profile skill --prune` 安装或升级 Skill 副本（自动剔除规范仓库自维护 `AGENTS.md`，默认不改写宿主项目规则文件）：

```bash
python3 scripts/sync.py --source . --target ../my-app --dest .agents/skills/frontend-standard --profile skill --prune
```

已同步完整分发副本的业务项目也可直接让 Agent 打开 `docs/frontend-standard/SKILL.md`。先确认项目规则、主规范 2.0 与 `tokens.json`，申报场景预设，再依任务从路由表选读全部 **6 份 `references/*.md`**（含新增的 `references/archetypes-and-theming.md`）。

- **Implement** 调用示例：“用 frontend-standard 的 Implement 模式（场景预设 `Console / Workbench`）实施本次表单改动，按 Tailwind v4 `@theme inline` 接线，跑通 `--audit-src`（及 `--brand`，若有覆写）并按清单记录验证结果。”
- **Design Review** 调用示例：“用 frontend-standard 的 Design Review 模式独立只读审查本次改动。按 `references/review-guide.md` 的五个镜头（含 WCAG+APCA、边框/标签预算、多层级选中与高对比联动）输出五节审查报告，区分静态线索与实测复验。”

## 1. 最短任务提示（单文件）

把 `FRONTEND-SPEC.md` 上传给 AI，并附上：

> 请先完整读取所附《前端与 VI 规范》，确认文件标注的内容版本，再进行我本次授权的前端开发。把它作为视觉、组件状态、布局、响应式与验收基线；先检查当前项目指令和现有组件，声明本次选用的场景预设（`Console / Workbench` / `Editorial / Reading` / `Dense Data / Canvas`）、页面模板、组件映射、品牌可配置项及冲突。复用组件并使用语义令牌，不擅自改产品名称、logo 或 VI。只拿到主规范时也要按其令牌表实现浅深主题、无灰边实心主/危按钮、独立占位与错框、三种用户偏好与完整状态；不能自行另造色值或忽略无障碍/滚动/触控规则。遵循更高优先级项目指令，冲突时列出，不自行覆盖。完成后按主规范与验收清单报告具体测试证据和未完成项。

## 2. 完整包放入项目

手动接入时，将 20 项分发文件按 `MANIFEST.sha256` 中的相对路径放入 `docs/frontend-standard/`。已用同步脚本生成受管块的项目可直接使用该块。

把以下片段**合并追加**到已有 `AGENTS.md`、`CLAUDE.md` 或所用开发工具的项目规则文件中，不覆盖原文件，不删除既有指令。路径按实际目录调整。项目规则文件格式不支持 Markdown 时按其合法格式转写同样含义，不盲目粘贴。

```markdown
## 前端与 VI 基线

涉及 UI/前端页面、主题、组件或品牌呈现的任务时：
1. 完整读取 docs/frontend-standard/FRONTEND-SPEC.md（内容版本 2.0）与 SKILL.md。
2. 按任务选读 docs/frontend-standard/references/*.md，交付前核对 CHECKLIST.md。
3. 以 tokens.json（v2）为机器真源，tokens.css 为可直接导入的变量；
   Tailwind CSS v4 使用 @custom-variant dark 与 @theme inline 映射语义令牌，
   严禁对完整 HEX 套 hsl()，严禁在业务代码中写硬编码色板或颜色字面量。
4. 先复用本项目组件与业务结构，开工前声明场景预设（Console / Editorial / Dense Canvas）；
   禁止未经批准更改产品名、logo、主色；批准的品牌覆写须写入 brand-overrides.css
   并通过 validate.py --brand 实算 382 组 WCAG+APCA 双指标。
5. 守住不可妥协内核：固定应用壳 100dvh 与独立主滚动、位置去重、rem 字号与无单位行高、
   桌面正文 14/22（.prose 为 15–16px / 1.75 / 65ch）、控件 36/32、触控主要操作 ≥44、
   边框预算（无套娃盒、无 ghost 悬停边框）、单卡 ≤3 徽标、无灰边实心主/危按钮、
   无 :active scale()、无玻璃拟态、三种用户偏好可叠加与 AI §16。
6. 浅深主题实现完整状态：必要控件轮廓用 control-border，占位用不透明 text-placeholder，
   错框用 danger-border + danger-text，弹层用 surface-elevated + shadow-overlay，
   多层级选中保留四层层级 + 左侧 2–3px focus 指示条。
7. 本规范不覆盖更高优先级的安全、业务及仓库规则；冲突须明确报告。
8. 提交前运行 validate.py --vendor --no-write 与 --audit-src <src>（有覆写加 --brand），
   逐条执行 CHECKLIST.md 并报告同路由同数据浅深/宽窄截图，未执行项写「未验证」。
```

若项目已有旧版本规范（如 v1.0），MUST 先对照 `CHANGELOG.md` 迁移指南列出差异并按授权范围迁移，不同时保留两个不明真源。跨多个 AI 工具使用时让各入口引用同一主规范路径，避免复制分叉。

## 3. 开工前的输出格式

```text
本次范围：实际授权的路由 / 组件
规则来源与优先级：项目规则 → Frontend Standard 2.0 / 经批准的品牌覆写
场景预设：Console / Workbench（默认） | Editorial / Reading | Dense Data / Canvas（可按路由声明）
组件复用：现有组件 → 本次用途 → 待补齐状态（含 Tailwind v4 / 令牌接线方式）
页面模板：§10.1–10.10 按实际选用
品牌与覆写：保留现有名称与资产（缺失仅纯文字）；是否涉及 brand-overrides.css 与 --brand 校验
差异与冲突：具体条款 / 解决方式 / 需要批准的覆盖
验收计划：--audit-src / --brand、浅深、宽窄与缩放、键盘与三偏好叠加、内容状态、同路由截图
```

不要求创建新的技术栈。React + TypeScript + shadcn/ui + Tailwind CSS v4 是候选，不是强制；Vue、Svelte 或已有组件库按同一语义实现，不为换肤迁移框架。

## 4. 开发中的约束

- 颜色、阴影、间距、圆角、动效与尺寸优先取 2.0 语义令牌；组件内禁止散落 HEX、`rgb()/oklch()` 或 Tailwind 内置色板类。
- 遵守边框预算与静默默认态：优先用留白与 `bg`/`surface`/`surface-subtle` 分层，禁止套娃卡片，禁止 `ghost`/文字按钮悬停弹出实线框，实心主/危按钮不套灰边补丁。
- 不将静态清册 demo 的字段、导航或占位品牌复制为其他产品业务结构。
- 不锁定 `html` 像素根字号；不将正文/核心字段主值压到 `12px`；不用统一 `opacity` 制造 `disabled` 或 `placeholder`。
- 不把仅 `@import tokens.css` 当成组件落地；真实组件状态、多层级选中、响应式、滚动轨道、三种偏好与可访问语义均须实现。
- 将品牌变更提案与普通开发分开；未经授权只保留产品现有 VI，不能声称「规范要求改名/换标」。

## 5. 提交前报告模板

使用 2.0 时，在业务项目根目录运行以下检查（将 `src` 与覆写路径替换为本次涉及的实际路径）：

```bash
python3 docs/frontend-standard/validate.py --vendor --no-write
python3 docs/frontend-standard/validate.py --audit-src src
# 若项目包含品牌颜色覆写，必须补充执行：
python3 docs/frontend-standard/validate.py --brand src/styles/brand-overrides.css
```

`--audit-src` 退出码 `1` 表示有待复核命中，按输出的 `path:line`、规则 ID（11 条）与规范条款逐项复核；需要机器可读输出加 `--json`。确需豁免按 `references/code-audit.md` 记录规则 ID 与具体可验证理由。结合浏览器复验填写报告：

```text
已改：文件 / 路由 / 组件
场景预设与规范对应：声明的预设、采用的模板（§10.1–10.10）、令牌映射及品牌配置
机器检查：--vendor / --audit-src / --brand 命令、通过数、命中与豁免统计（未运行则明确）
浏览器检查：浅深主题、视口与缩放、壳滚动、表单底栏、纯键盘与三偏好叠加
截图：同路由同数据，浅深 × 宽窄，注明所处内容态
偏离：条款、原因、批准依据
未完成：明确影响及下一步，不宣称已完成
```
