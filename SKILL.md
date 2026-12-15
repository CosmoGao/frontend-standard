---
name: frontend-standard
description: 在采用 Frontend Standard 2.0 的 Web 项目中，以 Implement 实施页面、主题、Tailwind v4 与组件，或以 Design Review 独立只读审查设计与源码是否满足 WCAG+APCA 双门禁及前端与 VI 规范。
---

# Frontend Standard 2.0

本文件是面向开发与审查 Agent 的双模式行动入口。执行任何任务前，先确认以下权威顺序，再按模式与任务路由表读取对应专项参考。

## 1. 优先级与冲突仲裁

1. **当前项目更高优先级规则**（安全、业务、权限、既有仓库指令）优先；本规范不得凌驾其上。
2. **[主规范](FRONTEND-SPEC.md)（v2.0）** 定义全部条款语义与验收门槛；**[语义令牌](tokens.json)** 与 **[CSS 变量](tokens.css)** 是同一版本的机器真源（`project-semantic-tokens-v2`，含 63 个颜色键、3 个分主题阴影与 `media` 偏好真源）。
3. **本 `SKILL.md` 与 6 份 `references/*.md`** 负责流程编排、正反工程样板与复验纪律，不单独放宽主规范门槛。

**冲突处置纪律**：发现规则冲突、文档与令牌漂移、或既有组件难以满足条款时，**严禁静默覆盖或自行折中**；须明确列出来源、条款号、用户与工程影响及已有批准依据，向维护者报告。沿用项目已批准的产品名、图形标识与组件体系，缺失图形标时仅展示纯文字，不为换肤迁移框架。

## 2. 不可妥协红线速查（Invariant Core）

无论产品形态与所选场景预设如何，以下 10 条底线均 **MUST** 满足：

1. **WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双门禁**（§3、§13）：正文 WCAG ≥4.5:1 且 APCA `|Lc| ≥ 75`；次要文字、链接、按钮、单行选中、状态与 AI 徽标 ≥4.5:1 且 `|Lc| ≥ 60`；独立不透明占位文字 `text-placeholder`（`opacity: 1`）≥4.5:1 且 `|Lc| ≥ 45`；必要控件轮廓、焦点、错框、实心按钮对容器表面与图表必要图形 ≥3.0:1；高对比轮廓 ≥4.5:1。
2. **唯一主题真源**（§14）：`html[data-theme="light"|"dark"]` 显式切换并持久化用户选择，系统偏好仅作首次回退；渲染前尽早设置防闪烁，严禁并存分叉的 `.dark` 真源。
3. **固定应用壳与独立主滚动**（§5）：视口锁定 `height: 100vh; height: 100dvh;`，仅主内容列（及分栏内部滚动区）承担页面纵向滚动，`body` 严禁产生第二个纵向滚动条；单屏仅保留一个当前位置信源，侧栏当前项不与同级面包屑重复。
4. **边框预算与静默默认态**（§2.5、§3）：留白与温和表面阶（`bg` / `surface` / `surface-subtle` / `surface-elevated`）优先于硬框，**严禁卡片内套带框卡片（套娃盒）**；必要交互控件用 `control-border`（3.85:1 / 3.87:1 甜区），错误边界用独立 `danger-border`，装饰分隔线用 `border`；**`ghost` 与文字按钮悬停/按下严禁弹出实线边框**。
5. **无灰边实心主/危按钮**（§3、§6）：浅深实心主按钮与危险按钮统一纯白字 `#FFFFFF`、深色悬停朝提亮方向演进、对 `surface` 与 `surface-elevated` 均 ≥3.0:1，**取消并禁止套用 `control-border` 灰边补丁**（深色可选顶部 `inset 0 1px 0 #FFFFFF24` 微高光）；单页仅一个主要操作组，组内最多一个实心主按钮。
6. **两类选中态明确分层**（§3.1）：单行导航项使用 `selected-bg` + `selected-fg`；多层级列表/卡片/表格行选中采用低饱和 `selected-bg` + 逻辑起始侧 `2–3px` `focus` 指示条，完整保留标题 `text`、次文 `text-muted`、独立状态徽标与行内动作四层信息层级。
7. **尺寸、字号与触控底线**（§4、§6–8、§12）：消费 `rem` 字号与无单位行高，不锁用户根字号；默认桌面正文 `14/22px`、窄屏 `16/24px`，正文/核心字段主值/按钮标签严禁压到 `12px`；单卡微徽标 `≤3` 个（`12/16px`、高 `22px`、圆角 `6px`）；桌面控件 `36px`/紧凑 `32px`，触控及 `pointer: coarse` 主要目标 **≥44×44px**；表格行 `min-height: 40px`（显式高密 ≥36px）自然撑开；表单采用「页头 / 滚动字段区 / 非滚动底栏」三行结构不遮末字段。
8. **克制动效与冲突形态拒绝**（§2.5、§4.2）：三档时长（`120/180/240ms`）配 `ease-out/in/standard`，过渡可随时打断，高频筛选与多选无逐行交错动画；按钮 `:active` 仅变色或边界，**严禁 `scale()` 缩放**；导航与表面**严禁玻璃拟态（Liquid Glass / `backdrop-filter: blur()`）**与苹果原生平台惯例。
9. **三种用户偏好与键盘无障碍**（§13.1）：`prefers-reduced-motion: reduce`（三档时长归零 + 静态 Skeleton）、`forced-colors: active`（实体轮廓 + 系统焦点）与 `prefers-contrast: more`（`focus-width: 3px` + 三态 `control-border*` 严格递增 ≥4.5:1）须可同时叠加生效；保留 `:focus-visible`，仅图标按钮与 Radix `*Trigger` 必具可访问名称。
10. **动词闭环、8 种内容态与 AI §16**（§2.5、§11、§16）：同一流程入口/进行中/反馈/结果动词一致，低中风险可逆优先即时执行 + 键盘可达 Undo；完整覆盖 8 种内容与异常态；AI 来源徽标与草稿容器消费 `ai-subtle`/`ai-text`/`ai-border`，流式生成须以 `AbortController` 防晚到写回并以 `aria-live="polite"` 按阶段播报，高风险写入先预览确认，提供无 AI 手动替代路径。

## 3. 场景预设选择树（Surface Archetypes）

开工前 MUST 按路由显式声明所选场景预设（未声明默认 `Console / Workbench`；同一产品可按路由组合，但均不得削弱第 2 节内核）：

```text
当前路由的核心任务是什么？
├─ 业务列表 / 详情 / 表单 / 总览 / 设置 / 控制台
│  └─ Console / Workbench（默认）
│     正文 14/22px（窄屏 16/24px）、控件 36/32px、表单 ≤800px、表行 min 40px
│     模板：§10.1–10.5、§10.7–10.10
├─ 长文阅读 / 知识库文档 / 情报研报 / Master-Detail 批注
│  └─ Editorial / Reading
│     外围壳沿用基线；阅读容器 .prose 为 15–16px / 行高 1.75 / max-width: 65ch
│     模板：§10.6、§10.10、§10.5、§10.9
└─ 高密数据表 / 日志指标检视 / 节点画布 / 多面板监控
   └─ Dense Data / Canvas
      工具栏默认可用 32px（粗指针主要触控仍 ≥44px）、显式高密表行 ≥36px 且多行撑开、
      全局 tabular-nums slashed-zero；模板：§10.1、§10.4–10.6、§10.9–10.10

是否需要经批准的品牌主色 / 选中 / 链接覆写？
├─ 否 → 直接消费 tokens.css 默认石板蓝 2.0 基线
└─ 是 → 集中写入 brand-overrides.css（并同步登记 project-brand.json 批准依据），
        合入前必跑 python3 <规范目录>/validate.py --brand <path> 全部 382 组通过
```

## 4. Implement（实施模式）工作流

适用于新增或修改页面、主题、控件与交互。按以下 5 步闭环推进：

1. **开工前盘点（先对齐再动代码）**
   - 核对项目规则与本规范优先级；声明授权路由、场景预设、页面模板（`§10.1`–`§10.10`）、现有组件复用映射、待补齐状态、品牌可配置项（缺失仅纯文字）与冲突项。
2. **令牌与框架接线**
   - 导入同版 [CSS 变量](tokens.css)，确保 `html[data-theme]` 唯一真源；Tailwind CSS v4 必须声明 `@custom-variant dark` + `@theme inline`（详见 `references/archetypes-and-theming.md`）；旧 v3 / shadcn 模板移除对完整 HEX 的 `hsl()` 包装。
   - 在组件层实际绑定 `rem` 字号/无单位行高、边界（`control-border` / `danger-border`）、弹层景深（`surface-elevated` + `shadow-overlay`）、全交互状态、8 种内容态、三种偏好与触控目标，不把仅导入变量当完成。
3. **品味预算与微工艺自检**
   - 核对边框预算（无套娃盒、无 `ghost` 悬停边框）、单卡 `≤3` 徽标、无灰边实心主/危按钮、多层级选中四层层级；
   - 落实 4 项现代 CSS 排版微工艺（`text-wrap: balance/pretty`、仅深色 `antialiased`、`tabular-nums slashed-zero`、`text-autospace: normal`）、Windows 微软雅黑无 `500` 回退、可打断动效与动词闭环。
4. **必跑机器校验（交付硬门禁）**

   ```bash
   # 1. 业务副本结构与 382 组双指标校验（只读不写报告）
   python3 <规范目录>/validate.py --vendor --no-write
   # 2. 业务源码 11 规则静态审计（须清零未豁免命中）
   python3 <规范目录>/validate.py --audit-src <业务源码目录>
   # 3. 如有品牌覆写，必跑 --brand 全套双指标与高对比单调性校验
   python3 <规范目录>/validate.py --brand <brand-overrides.css|project-brand.json>
   ```

5. **同路由同数据证据交付格式**
   - 逐项核对 [验收清单](CHECKLIST.md) 后，按固定字段交付：
     - **改动与映射**：改动文件、授权路由、声明的场景预设与模板、复用组件及消费令牌；
     - **机器校验**：实际运行的命令、通过数与 `--audit-src` 命中/豁免统计；
     - **浏览器实测**：纯键盘路径、焦点环、壳滚动、表单底栏、200% 缩放与三种偏好叠加结果；
     - **对照截图**：同路由、同数据集下的浅/深主题 × 宽窄视口（`1440×900`、`1024×768`、`768×1024`、`390×844`、`320px`）截图与内容态说明；
     - **偏离与未验证项**：批准依据、影响及明确写「未验证」，不把机器校验宣称为整站无障碍认证。

## 5. Design Review（独立只读审查模式）工作流

适用于验收已有设计、PR 或交付构建。**严格只读，不顺手修改业务源码**，修复交还获授权的实施环节：

1. **锁定复现基线**：记录提交 SHA/版本、路由、场景预设、样本数据、主题、视口与缩放、输入方式与偏好状态。
2. **源码线索与实测复验严格分层**：先跑 `--audit-src`（及 `--brand`，如有）定位候选，但源码命中只算「静态线索」；必须结合最终渲染 DOM、计算样式、可访问性树与实机交互复验后再定级。无法实测的项目单列待复验与证据缺口，严禁编造行号、对比度数值或严重度。
3. **按 5 个镜头顺序核验**（完整检查表与样例见 `references/review-guide.md`）：
   - **Lens 1 · 无障碍与双指标对比度（Critical）**：纯键盘闭环、弹层焦点锁与回焦、可访问名称、44px 触控、WCAG+APCA 实算与三偏好叠加；
   - **Lens 2 · 壳布局、滚动与响应式（High）**：固定壳与独立主滚动、位置去重、表单底栏防遮挡、表格最小行高与局部横滚、`.prose 65ch`、宽窄屏与 200%/400% 缩放；
   - **Lens 3 · 令牌、边框/标签预算与状态质感（High / Medium）**：浅深全状态、无灰边实心按钮、多层级选中四层层级、弹层景深、无套娃盒与无 `ghost` 悬停边框、单卡 `≤3` 徽标；
   - **Lens 4 · 交互、动效与 AI UX（Medium）**：可打断过渡与 Popover 锚点、无 `:active scale()`、高频零逐行动画、AI 令牌/流式中止/局部重试/高风险预览确认/无 AI 降级；
   - **Lens 5 · 文案闭环与工艺裁减（Medium / Low）**：跨流程动词一致、Undo vs 确认矩阵、错误三要素、空值「—」与零值「0」区分、装饰裁减。
4. **强制五节输出模板**：固定保留 `Summary`、`Critical`、`Improvements`、`Craft notes`、`What works` 五节；每条发现写齐 **What（触发条件与实测数值）+ Why（条款号与用户影响）+ Fix（`path:line`、最小改动与复测方法）**；无问题写「无」，同因合并，个人偏好不得作为整改依据。

```markdown
## Summary
版本/提交、范围与场景预设、复现条件、结论及未验证项。
## Critical
阻断项逐条给出 What / Why / Fix；无则写「无」。
## Improvements
按 High → Medium 排序，逐条给出 What / Why / Fix；无则写「无」。
## Craft notes
有明确条款依据的 Low 项，沿用 What / Why / Fix；无则写「无」。
## What works
点明值得保留的行为、对应条款及实测样本（缺样本注明证据缺口）。
```

## 6. 高频易误用 2.0 令牌速查

| 场景 | 正确消费令牌 | 严禁误用 |
|---|---|---|
| 必要控件轮廓（输入框/次按钮/复选框） | `--color-control-border` / `hover` / `active` | `--color-border` / `--border`（仅装饰分割线） |
| 错误输入框边界 vs 错误说明文字 | 边界 `--color-danger-border`，文字 `--color-danger-text` | 把 `danger-text` 当错框或把 `danger` 当正文 |
| 输入框占位文字 | `--color-text-placeholder`（保持 `opacity: 1`） | `--color-text-muted` 叠加 `opacity: 0.5` 或 `/50` |
| 实心主按钮 / 危险按钮 | `primary*` + `primary-fg` / `danger*` + `danger-fg`（无灰边） | 套 `control-border` 灰边补丁或深色悬停变暗 |
| 弹层 / 抽屉 / 菜单 / ⌘K 表面 | `--color-surface-elevated` + `--shadow-overlay` | 复用 `--color-surface` 或叠 `backdrop-blur` 玻璃态 |
| 多层级列表 / 卡片 / 表格行选中 | `selected-bg` + 起始侧 `3px` `focus` 指示条 + 四层层级 | 整卡统一刷成单色 `selected-fg` |
| AI 来源徽标与未采用草稿容器 | `ai-subtle` + `ai-text` + `ai-border`（草稿正文用 `text`） | 借用 `primary` / `info` / `success` 徽标冒充 |
| 代码块与形态化骨架屏 | `code-bg` / `code-border`；`skeleton-bg` / `skeleton-highlight` | 散落硬编码 HEX、`rgb()/oklch()` 或 Tailwind 色板类 |

## 7. 任务路由表（6 份专项参考）

| 遇到的任务或问题 | 必读专项参考 |
|---|---|
| 选择场景预设、配置 `.prose` 阅读容器、接入 Tailwind CSS v4、`--brand` 品牌覆写、实现多层级选中与深色弹层/实心按钮 | [场景预设与主题工程](references/archetypes-and-theming.md) |
| 排查全部 11 条 `--audit-src` 静态审计规则、核对 Bad/Good 修复、书写行内豁免与跨组件 DOM 复验 | [业务源码静态审计](references/code-audit.md) |
| 实现 AI 来源徽标/草稿容器、`AbortController` 流式中止 + `aria-live` 阶段播报、局部重试/diff 回退、高风险预览确认与无 AI 降级 | [AI 交互与恢复](references/ai-ux.md) |
| 配置三档时长与缓动曲线、可打断抽屉与 Popover 锚点、4 项现代 CSS 排版微工艺、Windows 微软雅黑回退与三种用户偏好 | [动效与中英文排版](references/motion-and-typography.md) |
| 落实边框预算与静默默认态、单卡 `≤3` 徽标预算、动词闭环、撤销 vs 确认矩阵、错误三要素/空零区分与装饰裁减 | [文案闭环与工艺防线](references/writing-and-craft.md) |
| 执行 5 镜头独立只读审查（含 APCA、边框/标签预算与高对比联动）、对照正反审查报告与套用五节输出模板 | [独立设计审查](references/review-guide.md) |
