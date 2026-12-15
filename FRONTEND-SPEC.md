# 前端与 VI 规范

版本：2.0 · 当前建议基线

日期：2026-12-15（Asia/Shanghai，UTC+8）

风格方向：低饱和石板蓝 · 文档语言：简体中文

## 1. 执行约定、决策来源与分层架构

本文件可单独交给开发 AI 使用。完整包的 `tokens.json` / `tokens.css` 是同一规范的机器表达；只有本文件时，AI MUST 按下表建立语义变量并逐项验收，不得把缺少附件当成另造设计的理由。

- **MUST（必须）**：验收门槛，不满足不得宣称已完成。
- **SHOULD（应当）**：默认执行；偏离时记录具体原因、影响和批准依据。
- **MAY（可以）**：项目可选，不得破坏 MUST。
- 与既有项目高优先级指令冲突时，MUST 说明冲突并遵循其优先级；不得借本文件覆盖安全、业务或仓库规则。
- `[沿用]`：来自已选低饱和石板蓝风格方向的颜色、密度与布局原则。
- `[细化]`：为可执行性补充的组件、场景预设、响应式、VI 和工程接入规则，是建议规范，不是既有实现事实。
- `[修订]`：为可访问性与视觉品味修订的硬约束；静态示例不作为豁免依据。
- `[可配置]`：由各项目提供产品参数；未提供时保留当前产品名称与标识，缺失的标识使用纯文字，不生成正式 logo。

历史决策依据（非公开资料，不作为外部获取依赖）：
1. 历史风格选型采用低饱和石板蓝，并确定中等密度、导航去重和固定应用壳原则。
2. 既有资产清单静态示例用于校验形态和页面模板；本规范将其提炼为跨项目规则，不绑定示例业务结构。
3. 2026-11-21 的内部设计系统调研提供语义令牌分层思路；本发布版未重新核验第三方包的最新 API 或许可证。

2026-11-23 发布的 `v1.0.0` 对应内容版本 1.0，固定版本入口见 README。内容版本 1.1 在其上补充交互、动效、用户偏好与 AI 生成式规则。内容版本 **2.0** 完整保留既有语义键名与文件路径，升级为「不可妥协内核 + 三种官方场景预设」架构、光学色板 2.0、WCAG 2.x + W3 APCA 双指标门禁、高频组件模板与 Tailwind CSS v4 接入指南（详见 §15）。

### 1.1 不可妥协内核与三种官方场景预设 [细化]

本规范自 2.0 起分为两层：**不可妥协内核（Invariant Core）**与**三种官方场景预设（Surface Archetypes）**。不同产品形态按场景选择预设，但任何预设均 MUST 完整遵守不可妥协内核。

**不可妥协内核（所有场景 MUST 共同遵守，不得削弱）：**

1. **WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标门禁**：法定相对亮度与人眼感知对比度同时达标（见 §3、§13）。
2. **`html[data-theme]` 显式持久化主题真源**：唯一主题状态设在 `html[data-theme="light"|"dark"]` 并持久化用户选择，系统偏好仅作首次回退（见 §14）。
3. **固定应用壳与独立主滚动**：视口锁定 `100dvh`（保留 `100vh` 回退），仅主内容区承担页面纵向滚动，侧栏与顶栏不随内容滚走（见 §5）。
4. **当前位置去重**：单屏仅保留一个当前位置表达信源，禁止侧栏选中态与同级面包屑重复（见 §5）。
5. **触控与键盘无障碍底线**：触控与粗指针主要交互目标 MUST ≥44×44px；保留可见 `:focus-visible` 轮廓与完整键盘操作路径（见 §6、§13）。
6. **表单与表格结构底线**：表单采用「页头 / 滚动字段区 / 非滚动底栏」三行固定底栏结构；表格数据行保证最小行高（标准 40px）且多行内容自然撑开（见 §7、§8）。
7. **8 种内容与异常态完整覆盖**：首次无数据、筛选无结果、初次加载、后台刷新、读取失败、无权限、离线、局部失败（见 §11）。
8. **三种用户偏好支持**：完整响应 `prefers-reduced-motion: reduce`、`forced-colors: active` 与 `prefers-contrast: more`，且三者可同时叠加生效（见 §13.1）。
9. **明确拒绝的冲突形态**：按钮 `:active` 禁止 `scale()` 缩放；导航与内容表面禁止玻璃拟态（Liquid Glass / `backdrop-filter: blur()` 拟态导航卡片）与苹果原生平台惯例（见 §2.5、§4.2）。
10. **动词闭环与 AI Native 契约**：同一流程从入口到结果状态动词一致；所有 AI 生成与高风险代理操作严格遵循 §16。

**三种官方场景预设（开工前 MUST 显式声明其一；未声明时默认 `Console / Workbench`）：**

| 场景预设 | 适用产品与典型路由 | 正文与阅读排版 | 控件与密度约定 | 典型配套模板（§10） |
|---|---|---|---|---|
| **`Console / Workbench`（默认）** | 控制台、工作台、后台管理、业务列表/详情/表单/总览/设置 | 石板蓝基线；桌面正文 `0.875rem / 1.5714`（14/22px），窄屏 `1rem / 1.5`（16/24px）；表单宽 `≤800px` | 默认控件 `36px`（`--control-h`），次级紧凑 `32px`（`--control-h-compact`）；表格最小行高 `40px` | `10.1`–`10.5`、`10.7`–`10.10` |
| **`Editorial / Reading`** | 长文阅读、知识库文档、情报分析、研报审核与批注 | 外围壳沿用基线；阅读正文容器 `.prose` 使用 `0.9375rem–1rem / 1.75`（15–16px、行高 1.75）、**`max-width: 65ch`**（约 35–42 汉字/行，纠正旧版笼统 `800px` 阅读行宽过宽的问题）；完整 `h1–h4` / `blockquote` / 代码块 / citation 上标脚注；允许文章标题采用经批准衬线体混排（中文仍保持 `letter-spacing: 0`） | 外围操作壳遵循 `36px`/`32px` 与粗指针 `≥44px`；侧栏与列表区强调静默默认态与多层级选中态 | `10.6`、`10.10`、`10.5`、`10.9` |
| **`Dense Data / Canvas`** | 高密度数据表、日志/指标检视、节点拓扑画布、多面板监控大屏 | 正文与主值守住清晰字号（不将核心数据压到 `12px`）；全局数值与指标启用 `tabular-nums slashed-zero` | 工具栏与次级面板控件默认可用 `32px` 紧凑态（粗指针主要触控仍 MUST ≥44px）；标准数据行 `40px`，显式高密模式不低于 **`36px`** 且多行自然撑开；支持可键盘调整的分栏缩放 | `10.1`、`10.4`–`10.6`、`10.9`–`10.10` |

同一产品 MAY 按路由组合不同预设（例如管理路由采用 `Console / Workbench`，文档详情阅读容器采用 `Editorial / Reading`），但 MUST 在开工前按路由声明，且不得在任何预设下绕过不可妥协内核或擅自修改全局语义色板。

## 2. 视觉原则与 VI 总体结构

[沿用] 内容优先、冷静克制、中等信息密度（具体按 §1.1 场景预设适配）。背景与表面使用低饱和蓝灰中性色；蓝色集中用于主操作、当前项、焦点和链接。MUST 以排版、留白、温和表面色阶与精准对齐建立层级，而不是大按钮、满屏彩色卡片、层层套框或厚重阴影。

[细化] 跨项目共用的是语义色、字体体系、控件形态、间距、状态语言和布局骨架。产品名称、产品图形标、字标、专属图片和应用图标是独立插槽。MUST NOT 自动给项目改名或让不同产品共用一个虚构 logo。示例页面仅用于说明列表/详情形态，不决定其他项目的栏目、字段和业务结构。

### 2.1 产品标识、字标与组合 [可配置]

- 产品配置 SHOULD 包含 `nameZh`、`nameEn`、`shortName`、`logoLight`、`logoDark`、`appIcon`、`favicon`、`logoClearSpaceRatio`、`logoMinSizePx`、主题覆盖及版本。名称与资源缺失使用 `null`，不猜测。
- 没有正式图形标时 MUST 只显示产品现有名称；不得把占位图标当作定稿。
- 字标默认使用本规范 `font-sans`，中文 `1rem / 1.5`（16/24px）、`600`；英文与中文同排时 SHOULD 同基线，间隔 `8px`，英文 `0.875rem / 1.5714`（14/22px）、`500`。空间不足可仅保留主名称；不得强行塞两行挤压导航。
- 新标志的**建议约束**：以图形标边长 `S` 为基准，四周安全区至少 `0.25S`；独立图形标最小 `20px`，带字标横向组合整体高度至少 `24px`；侧栏建议图形标 `32px`。正式品牌文件给出更严格值时采用正式值。
- 浅底用深色/彩色批准版，深底用浅色/反白批准版；MUST 保持原始比例、字距和颜色，不描边伪造反白、不拉伸、不加阴影、不裁掉安全区。文字字标仍 MUST 通过相应文字对比度。
- 图形标使用已批准 SVG（含 `viewBox`，无脚本和外链），位图提供透明 PNG `1×/2×`。有文字产品名在旁时图形为装饰并设空替代文本；独立链接标识 MUST 有产品名可访问名称。

### 2.2 应用图标与 favicon [细化/可配置]

品牌资产 SHOULD 交付 `logo-light.svg`、`logo-dark.svg`、`mark.svg`、`favicon.svg`、16/32px PNG favicon、180px Apple touch icon、192/512px manifest icon；需要 PWA 时提供独立 maskable 版本并在中心 80% 直径安全圆内保留必要图形。MUST 在 16/32px 真正缩小检查，图标中不放无法辨认的长产品名。资产清单和授权状态记录在项目品牌配置旁；未交付不阻塞通用组件落地，采用现有品牌资产或文字入口。

### 2.3 图标、插图、图片

- MUST 每个项目采用同一套线性图标；默认 24×24 网格、1.75px 描边、round 端点/连接；正文操作显示 `16px`，导航 `20px`，空态 `24–48px`。已有图标库为 `2px` 时可整套保持 `2px`，但不得混搭线宽风格。
- MUST 用 `currentColor`；必要图标对相邻背景至少 3:1。状态必须同时有文字/图形，不靠红绿区分。仅装饰图标设 `aria-hidden="true"`。
- 插图 SHOULD 用扁平、少量蓝灰面与单一线性轮廓，不做大面积渐变、玻璃拟态或高饱和 3D。空状态插图占内容高度 SHOULD 不超过 `160px`，不能挤走操作。
- 图片 SHOULD 保持真实内容、统一裁切比例、标明信息性替代文本；装饰图用空 `alt`。文字不要烧进图片；不得用库存图暗示真实客户/设备。资源必须记录来源及使用权。

### 2.4 品牌色、功能色与图表

- MUST 将品牌蓝与 `success`/`warning`/`danger`/`info` 以及 AI 语义色（`ai-*`）独立映射，不用蓝色同时表示「已成功」，也不把 AI 徽标混作普通状态标签。信息色可同属蓝系，但只在语义信息容器使用并配图标/标签。
- 图表分类按 `chart-1…6` 固定顺序；同实体在跨图和跨主题中保持序号。MUST 配直接标签、图例或纹理，折线另用点形/虚线区分；超过 6 类时分组或提供可切换表格。
- 图表 token 针对 `bg` / `surface` / `surface-subtle` / `surface-elevated` 的线条与必要图形对比度校验 ≥3:1；不保证任意两种图表颜色之间 ≥3:1。相邻实心色块 MUST 加表面色分隔或独立描边并人工复验；禁止只用色相作为类别唯一线索。
- 字体、状态语义方向、信息架构、控件密度、`focus` 和 `control-border` 门槛不是品牌随意覆盖项。主色/选中/链接等可按产品主题提案写入 `brand-overrides.css` / `project-brand.json` 覆盖，但 MUST 同时补齐浅深、hover/active/fg 并通过 `python3 validate.py --brand <path>` 实算全部 WCAG + APCA 组合（见 §14.3）；单个页面不得自行换色。

### 2.5 边框预算、静默默认态与文案工艺防线 [修订 + 细化]

**边框预算与静默默认态（Border Budget & Quiet Defaults）：**

- **温和面差优先于硬边框**：优先通过留白（4/8 间距序列）与 `bg` / `surface` / `surface-subtle` 的温和表面色阶建立区块层次，减少整屏线框噪点；结构分隔线仅用单条 `1px solid var(--color-border)`。
- **严禁套娃盒（卡片内嵌套带框卡片）**：主内容卡片内部的子分区 SHOULD 通过留白、`surface-subtle` 轻底或单条内部分隔线区隔，MUST NOT 在带边框的卡片内部继续层层包裹带框子卡片。
- **非主操作默认静默**：工具栏次级操作、行内操作、折叠触发器与辅助图标按钮默认保持视觉静默；`ghost` 与文字按钮默认无框，**悬停（`:hover`）与按下（`:active`）严禁弹出实线边框**，仅使用 `surface-hover` / `surface-active` 背景色或 `link-hover` / `link-active` 前景色提供反馈（键盘焦点仍显示 `:focus-visible` 轮廓，`forced-colors: active` 下遵循系统轮廓）。
- **克制使用 `control-border`**：仅给需要明确交互边界的输入框、文本域、原生选择控件、次按钮与复选框/单选框使用 `control-border`，控制单屏边框数量，避免界面退化为高噪点铁丝网线框。

**形态、文案闭环与装饰裁减：**

- 控件为 `8px` 圆角矩形，非默认胶囊；标签类徽标 `6px`，内容卡片与弹层 `12px`。按钮文案 SHOULD 用短动词宾语，例如「新建记录」「保存修改」「导出清单」。确认框 MUST 说清对象和后果；错误给原因和下一步，不仅显示「出错了」。语气简洁、明确，不夸张庆祝，不用晦涩代码代替用户可读说明。日期、数字、单位遵循项目地区设置；破折号「—」表示无值且与零值「0」区分。
- 同一操作的入口、进行中、完成反馈和结果状态 MUST 使用同一动词。例如「发布」→「发布中…」→「已发布《使用说明》」→「已发布」。若保存草稿和发布是两个动作，分别给出入口和反馈。
- 低、中风险且可逆的操作 SHOULD 立即执行，在反馈中提供键盘可达的「撤销」。撤销须恢复原对象和位置。只有真正不可逆或影响重大的破坏性操作才使用模态确认，执行前列出对象、范围、后果及可恢复性；AI 发起的高风险写操作另见 §16.4。
- 交付前 MUST 做一次「无信息增量装饰裁减」。去掉无语义大数字渐变 Hero、无顺序意义的 `01/02/03` 装饰编号、玻璃拟态卡片或导航，以及缺少统计口径的彩色假 KPI 卡片。保留能说明步骤先后、数据范围或下一步操作的信息。

## 3. 颜色令牌 [沿用 + 修订]

所有颜色 MUST 通过语义 token 引用；组件不得散落十六进制、硬编码 `rgb()/oklch()` 或框架硬编码色板类。浅深同名一一对应。CSS 颜色是**完整 sRGB HEX**（仅遮罩 `overlay` 为 HEX8），直接消费 `var(--color-text)`，不能写成 `hsl(var(--color-text))`。`tokens.json` 使用 `themes.light` / `themes.dark`（含分主题阴影 `shadow-*`）与 `media`（用户偏好真源）。

[修订] 2.0 光学色板对关键语义与边界规则作出如下明确修订：

- **结构装饰边线与必要控件边界分离**：`border`、`code-border`、`ai-border` 同属**结构装饰边线**（用于区块分隔、代码块边界与 AI 容器边界，不充当交互控件的唯一可辨轮廓）；必要的输入框、次按钮、复选框/单选框轮廓 MUST 使用 `control-border`（2.0 已收敛至浅 `3.85:1` / 深 `3.87:1` 甜区，且对 `surface-active` 仍 ≥3.0:1，将更高对比度留给 `hover`/`active` 与 `prefers-contrast: more`）。
- **取消实心主/危按钮灰边补丁**：浅色实心按钮以及 2.0 中在全部容器表面（含 `surface` 与 `surface-elevated`）均已满足非文本 `≥3.0:1` 的深色实心主按钮（`#2866EC`）、危险按钮（`#D23136`）及状态实心块，**取消并禁止套用 `control-border` 灰边外轮廓**；深色实心主/危按钮 MAY 在顶部添加 `1px` 微亮内高光（`box-shadow: inset 0 1px 0 #FFFFFF24`）以增强边缘立体感。深色实心主/危按钮统一采用纯白文字（`#FFFFFF`），悬停统一朝提亮方向演进。
- **三级表面阶与景深分离**：新增 `surface-subtle`（下沉凹槽、表头、Segmented 轨道、轻度区隔底）与 `surface-elevated`（弹层、抽屉、下拉菜单与 Command Palette 抬升面）；深色主题建立 `bg (#0B1120)` → `surface (#131C2E)` → `surface-elevated (#1A263D)` 三级光学阶梯（每级 OKLCH `ΔL ≥ +0.04`），配合分主题 `shadow-overlay` 形成自然景深。
- **独立占位文字与独立错误边界**：占位文字 MUST 使用不透明的 **`text-placeholder`**（`opacity: 1`，在全部中性表面同时满足 WCAG ≥4.5:1 与 APCA `|Lc| ≥ 45`，不再混用 `text-muted` 或额外叠加透明度）；错误输入框边界 MUST 使用独立 **`danger-border`**（与高明度 `danger-text` 解耦，消除深色模式下错框偏粉发虚的问题），独立错误说明文字与状态文字仍使用 `*-text`，不要把实心按钮填色直接当正文。
- **工程与 AI 专用语义组**：`code-bg` / `code-border` 用于行内代码、代码块与长编号容器；`skeleton-bg` / `skeleton-highlight` 用于形态化骨架屏（§10.10）；`ai-subtle` / `ai-border` / `ai-text` 用于 AI 来源徽标与 AI 草稿容器（§16）。
- **分主题阴影体系**：`shadow-card`（浅深均为 `none`，保证内容卡片扁平无重影）、`shadow-sm`（Segmented Control 活动滑块等轻抬升控件）与 `shadow-overlay`（Dialog / Drawer / Popover / Command Palette 弹层阴影，深色内置高不透明环境影与顶部 `1px` 微亮内高光）均迁入 `themes.light` / `themes.dark`（CSS 输出仍为 `--shadow-*`，详见 §4）。
- **高对比模式三态联动真源**：`prefers-contrast: more` 下的 `control-border` / `control-border-hover` / `control-border-active` 与 `focus-width: 3px` 已写入 `tokens.json` `media` 真源并与 `tokens.css` 双向同步，三态在全部 6 级中性表面上均 ≥4.5:1 且严格单调递增（见 §13.1）。

| 颜色语义（CSS 前缀 `--color-`） | 浅色 | 深色 | 用途 |
|---|---|---|---|
| `bg` | `#F6F8FB` | `#0B1120` | 页面底色 |
| `surface` | `#FFFFFF` | `#131C2E` | 主内容卡片表面 |
| `surface-subtle` | `#F1F5F9` | `#0F172A` | 下沉凹槽 / 表头 / Segmented 轨道 / 轻区隔底 |
| `surface-elevated` | `#FFFFFF` | `#1A263D` | 弹层 / 抽屉 / 菜单抬升面 |
| `surface-hover` | `#EFF3F8` | `#1A253A` | 次按钮 / ghost / 行 / 导航 hover |
| `surface-active` | `#E4EBF2` | `#223049` | 次按钮 / ghost / 行 / 导航 active |
| `border` | `#E2E8F0` | `#243248` | 结构装饰分割线，不用于必要控件轮廓 |
| `text` | `#0F172A` | `#F1F5F9` | 正文 / 必要图标 |
| `text-muted` | `#475569` | `#AEBFD6` | 次要文字 / 辅助说明 |
| `text-placeholder` | `#5B6A7E` | `#8EA2BC` | 独立占位文字，不透明（WCAG ≥4.5 / APCA ≥45） |
| `primary` | `#2563EB` | `#2866EC` | 主按钮实心（全容器表面 ≥3.0:1，免灰边） |
| `primary-hover` | `#1D4ED8` | `#2E6CF0` | 主按钮 hover（深色朝提亮演进） |
| `primary-active` | `#1E40AF` | `#2B69EE` | 主按钮 active |
| `primary-fg` | `#FFFFFF` | `#FFFFFF` | 主按钮纯白文字 |
| `selected-bg` | `#EFF6FF` | `#172747` | 当前项 / 选中容器低饱和背景 |
| `selected-fg` | `#1D4ED8` | `#93C5FD` | 单行导航选中文字 / 图标 |
| `focus` | `#2563EB` | `#60A5FA` | 可见焦点环与多层级选中起始侧 2–3px 指示条 |
| `link` | `#1E56D8` | `#8AC0FF` | 链接 / 文字按钮 |
| `link-hover` | `#1745B5` | `#AAD2FF` | 链接 hover |
| `link-active` | `#123691` | `#CBE4FF` | 链接 active |
| `control-border` | `#768396` | `#667A93` | 必要控件轮廓（3.85:1 / 3.87:1 精致甜区） |
| `control-border-hover` | `#526074` | `#8EA2BC` | 必要控件轮廓 hover |
| `control-border-active` | `#334155` | `#CBD5E1` | 必要控件轮廓 active |
| `disabled-bg` | `#F1F5F9` | `#182235` | 真正禁用控件底色 |
| `disabled-fg` | `#64748B` | `#64748B` | 真正禁用控件文字 |
| `disabled-border` | `#CBD5E1` | `#243248` | 真正禁用控件边界 |
| `overlay` | `#0F172A66` | `#020617B8` | 弹层遮罩（HEX8），不能承载正文 |
| `code-bg` | `#F1F5F9` | `#0F172A` | 行内代码 / 代码块 / 长编号容器底色 |
| `code-border` | `#DCE3EC` | `#243248` | 代码块结构装饰边界 |
| `skeleton-bg` | `#E6ECF3` | `#1A253A` | 形态化骨架屏静态底色 |
| `skeleton-highlight` | `#F3F6FA` | `#24324B` | 形态化骨架屏高亮扫光色 |
| `ai-subtle` | `#EEF2FF` | `#1E1F47` | AI 来源徽标与草稿容器浅底 |
| `ai-border` | `#C7D2FE` | `#43468C` | AI 来源徽标与草稿容器结构装饰边界 |
| `ai-text` | `#4338CA` | `#C7D2FE` | AI 来源徽标与草稿标头文字 |
| `success` | `#147539` | `#16803E` | 成功实心状态块 |
| `success-fg` | `#FFFFFF` | `#FFFFFF` | 成功实心上文字 |
| `success-subtle` | `#E8F6ED` | `#102A1E` | 成功浅底容器 |
| `success-on-subtle` | `#14532D` | `#9EE6B8` | 成功浅底上文字 |
| `success-text` | `#147539` | `#8AE0AB` | 中性表面上的成功说明文字与图标 |
| `warning` | `#9A4A00` | `#E8AE49` | 警告实心状态块 |
| `warning-fg` | `#FFFFFF` | `#140D02` | 警告实心上文字 |
| `warning-subtle` | `#FFF6E8` | `#2F220E` | 警告浅底容器 |
| `warning-on-subtle` | `#7A3B00` | `#F6D399` | 警告浅底上文字 |
| `warning-text` | `#9A4A00` | `#F4CB83` | 中性表面上的警告说明文字与图标 |
| `danger` | `#C81E1E` | `#D23136` | 危险实心按钮 / 状态块（全容器表面 ≥3.0:1，免灰边） |
| `danger-hover` | `#A51818` | `#D9383D` | 危险实心 hover（深色朝提亮演进） |
| `danger-active` | `#891515` | `#D43338` | 危险实心 active |
| `danger-fg` | `#FFFFFF` | `#FFFFFF` | 危险实心纯白文字 |
| `danger-subtle` | `#FDECEC` | `#361619` | 危险浅底容器 |
| `danger-on-subtle` | `#8F1212` | `#FFB4B2` | 危险浅底上文字 |
| `danger-text` | `#B91C1C` | `#FFA4A1` | 中性表面上的错误说明文字与图标 |
| `danger-border` | `#C81E1E` | `#E5484D` | 独立错误输入框边界（与 `danger-text` 解耦） |
| `info` | `#0369A1` | `#0475B2` | 信息实心状态块 |
| `info-fg` | `#FFFFFF` | `#FFFFFF` | 信息实心上文字 |
| `info-subtle` | `#E8F4FB` | `#10293B` | 信息浅底容器 |
| `info-on-subtle` | `#0C4A6E` | `#AEE0FA` | 信息浅底上文字 |
| `info-text` | `#0369A1` | `#9AD7F7` | 中性表面上的信息说明文字与图标 |
| `chart-1` | `#2563EB` | `#60A5FA` | 图表序列 1（对容器表面 ≥3.0:1） |
| `chart-2` | `#0F766E` | `#2DD4BF` | 图表序列 2 |
| `chart-3` | `#7E22CE` | `#C084FC` | 图表序列 3 |
| `chart-4` | `#9A4A00` | `#E5A84B` | 图表序列 4 |
| `chart-5` | `#BE185D` | `#F472B6` | 图表序列 5 |
| `chart-6` | `#475569` | `#AEBFD6` | 图表序列 6 |

### 3.1 合法组合与交互状态 [修订]

- **正文、次要文字与必要图标**：`text` / `text-muted` 对全部 6 级中性表面（`bg`、`surface`、`surface-subtle`、`surface-elevated`、`surface-hover`、`surface-active`），以及 `selected-bg`、`code-bg`、`ai-subtle` 容器背景。
- **占位文字**：`text-placeholder` 对中性表面，MUST 保持 `opacity: 1`，不得叠加额外透明度或以 `text-muted` 混用。
- **两类选中态明确区分**：
  - **单行导航选中态**（侧栏导航项、单行 Tab、单行菜单选项）：使用 `selected-bg` 作为背景、`selected-fg` 作为文字与图标前景色，并配合字重（`500`）与程序化选中属性（`aria-current` / `aria-selected`）；
  - **多层级列表/卡片选中态**（Master-Detail 列表项、带标题/摘要/时间戳/徽标的卡片或复杂表格行）：使用低饱和 `selected-bg` 作为底色 + 逻辑起始侧 **`2–3px` `focus` 指示条**（如 `border-inline-start: 3px solid var(--color-focus)`），并**完整保留内部四层信息层级**——主标题用 `text`、次要说明与时间戳用 `text-muted`、状态徽标保留其独立状态令牌、行内动作保持各自语义，**不再强制将整张卡片刷成单色 `selected-fg`**。
- **实心主按钮与危险按钮**：`primary-fg` 对 `primary` / `primary-hover` / `primary-active`；`danger-fg` 对 `danger` / `danger-hover` / `danger-active`。浅深均在所有容器表面满足 ≥3.0:1，不套 `control-border` 灰边；深色 MAY 在顶部叠 `inset 0 1px 0 #FFFFFF24` 微高光。
- **状态徽标与说明**：`X-fg` 对 `X`，或 `X-on-subtle` 对 `X-subtle`；独立状态说明与必要状态图标使用 `X-text` 对中性表面。
- **代码与 AI 容器**：代码容器使用 `text` / `text-muted` 对 `code-bg`（配 `code-border` 装饰边）；AI 来源徽标使用 `ai-text` 对 `ai-subtle`（配 `ai-border`），AI 草稿容器在 `ai-subtle` 底色上用 `ai-text` 标示标头、用 `text` / `text-muted` 承载草稿正文。
- **文字链接**：`link` / `link-hover` / `link-active` 对中性表面，正文内默认有下划线，不能只凭颜色区分。
- **次按钮与 `ghost`**：次按钮为 `text` + `surface` → `surface-hover` → `surface-active` 配 `control-border` 三态；`ghost` 默认透明无框，交互仅切 `surface-hover` → `surface-active` 背景色，**悬停与按下严禁弹出实线边框**，且仅放置于已校验的中性表面。
- **必要控件轮廓与焦点**：`control-border` → `control-border-hover` → `control-border-active`；错误边界使用 **`danger-border`**（独立错误文案用 `danger-text`）；焦点环使用 `focus`，默认 `2px` 宽（`prefers-contrast: more` 为 `3px`），与控件留 `focus-offset`（`2px`）间隙。焦点环放在中性表面邻接区域；放到彩色区域必须增加中性隔离并重新测量。
- **禁用与只读**：`disabled-bg` / `disabled-fg` / `disabled-border` 仅用于真正不可操作项，禁用控件是对比度要求的例外；MUST NOT 用整组件 `opacity`，也不能借禁用样式表示普通只读信息。只读信息沿用正常文字对比度。
- **扩展与覆写实算**：不在表内的新组合或品牌覆写 MUST 通过 `python3 validate.py --brand <path>` 或等效双指标实算验证后写入项目扩展 token；不能因为单个颜色「通过」就推定任意背景组合都通过。

## 4. 排版、间距、尺寸、层级与动效 [沿用 + 修订]

[沿用 + 细化] 默认 `Console / Workbench` 场景下，桌面正文为 `0.875rem / 1.5714`（16px 根下等价 14/22px），窄屏正文与输入为 `1rem / 1.5`（16/24px）；表格不得为塞入更多行而把正文压到 `12px`。`Editorial / Reading` 阅读容器 `.prose` 使用 `0.9375rem–1rem / 1.75`（15–16px、行高 1.75）与 `max-width: 65ch`。用户浏览器缩放时不得裁字。

标题：区块 `1rem / 1.5`（16/24px）、分区 `1.25rem / 1.4`（20/28px）、页标题 `1.5rem / 1.3333`（24/32px），字重 `600`。正文 `400`，字段标签与按钮 `500`。等宽字体（`font-mono`，`"IBM Plex Mono"` 置于 `ui-monospace` 之前）用于 IP、编号、代码与指标；长编号允许复制。MUST 一个页面有且仅有一个 `<h1>`，标题级别不跳跃。

**Badge / Tag 契约与 `12px`（`0.75rem`）条款边界：**

- **Badge / Tag 微标签规格**：`font-size: 0.75rem`（12px）、`line-height: 1.3333`（16px）、`font-weight: 500`、高度 `22px`、横向内边距 `6–8px`、圆角 `6px`（`--radius-badge`）；**单张卡片或单行列表建议 `≤3` 个微标签**，超出时折叠为 `+N` 并在详情或聚焦说明中展开；徽标仅作信息展示，不充当小触控按钮（可交互筛选标签须满足 §6 目标尺寸）。
- **`12px` 适用边界澄清**：允许用于结构化微徽标（Badge / Tag）、表格次级元信息、非关键时间戳与图表刻度标注；**MUST NOT 用于正文段落、列表/详情核心字段主值、输入框文字或按钮标签**。

共享令牌如下：全部字号令牌已采用 16px 根下等价 `rem` 值、行高已采用无单位数值，直接消费即可原生尊重用户浏览器字号缩放；间距、圆角与控件骨架采用 `px` 参考值，MUST NOT 锁定用户字号或禁用缩放：

| 共享 token（CSS 前缀 `--`） | 值 |
|---|---|
| `font-sans` | `system-ui, "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif` |
| `font-mono` | `"IBM Plex Mono", ui-monospace, "Noto Sans Mono CJK SC", "SFMono-Regular", Menlo, Consolas, monospace` |
| `font-size-body` | `0.875rem` |
| `line-height-body` | `1.5714` |
| `font-size-mobile` | `1rem` |
| `line-height-mobile` | `1.5` |
| `font-size-small` | `0.75rem` |
| `line-height-small` | `1.5` |
| `font-size-title-sm` | `1rem` |
| `line-height-title-sm` | `1.5` |
| `font-size-title-md` | `1.25rem` |
| `line-height-title-md` | `1.4` |
| `font-size-title-lg` | `1.5rem` |
| `line-height-title-lg` | `1.3333` |
| `font-weight-body` | `400` |
| `font-weight-label` | `500` |
| `font-weight-heading` | `600` |
| `space-1` | `4px` |
| `space-2` | `8px` |
| `space-3` | `12px` |
| `space-4` | `16px` |
| `space-5` | `24px` |
| `space-6` | `32px` |
| `space-7` | `48px` |
| `radius-control` | `8px` |
| `radius-card` | `12px` |
| `radius-badge` | `6px` |
| `border-width` | `1px` |
| `control-h` | `36px` |
| `control-h-compact` | `32px` |
| `control-h-touch` | `44px` |
| `table-row-h` | `40px` |
| `sidebar-w` | `232px` |
| `header-h` | `56px` |
| `content-max` | `1440px` |
| `form-max` | `800px` |
| `dialog-max` | `560px` |
| `drawer-w` | `480px` |
| `focus-width` | `2px` |
| `focus-offset` | `2px` |
| `icon-sm` | `16px` |
| `icon-md` | `20px` |
| `icon-lg` | `24px` |
| `icon-stroke` | `1.75` |
| `duration-fast` | `120ms` |
| `duration-normal` | `180ms` |
| `duration-slow` | `240ms` |
| `ease-out` | `cubic-bezier(0.22, 1, 0.36, 1)` |
| `ease-in` | `cubic-bezier(0.4, 0, 1, 1)` |
| `ease-standard` | `cubic-bezier(0.2, 0, 0, 1)` |
| `z-header` | `20` |
| `z-popover` | `40` |
| `z-overlay` | `60` |
| `z-toast` | `80` |

分主题阴影令牌（在 `tokens.json` 中位于 `themes.light` / `themes.dark`，CSS 输出仍为 `--shadow-*`）：

| 阴影语义（CSS 前缀 `--`） | 浅色 | 深色 | 用途 |
|---|---|---|---|
| `shadow-card` | `none` | `none` | 卡片默认扁平无重影 |
| `shadow-sm` | `0 1px 2px #0F172A0F` | `0 1px 2px #02061766, inset 0 1px 0 #FFFFFF0D` | 轻抬升（Segmented 滑块等） |
| `shadow-overlay` | `0 1px 2px #0F172A0F, 0 10px 28px #0F172A1F` | `0 16px 40px #020617AD, inset 0 1px 0 #FFFFFF12` | 弹层/抽屉阴影（深色带顶部 1px 微亮内高光） |

默认间距取 4/8 序列：4、8、12、16、24、32、48px。表单 label 到输入 `4px`，字段间 `16px`，分组间 `24px`，页面区块间 `24px`；桌面内容左右 `32px`，上 `24px`；窄屏四周 `16px`。图标与文案 `8px`，按钮横向 padding `12px`（触控 `16px`）。主内容最大宽 `1440px`（超过居中），表单区建议 `≤800px`（`--form-max`），长文阅读容器 `.prose` 使用 `max-width: 65ch`（约 35–42 汉字/行），数据表可占满主列。

边框默认 `1px`；卡片默认扁平（`shadow-card: none`），轻抬升用 `shadow-sm`，弹层/抽屉/菜单用 `surface-elevated` + `shadow-overlay`。不得通过嵌套带框卡片制造层级（见 §2.5）。

### 4.1 中英文光学排版、现代 CSS 微工艺与系统细节 [细化]

- **基础光学排版**：全局启用 `font-optical-sizing: auto`，让支持光学尺寸的字体按实际字号调整字形。中文正文与中文标题 MUST 保持 `letter-spacing: 0`。仅对 `≥20px` 的大字号拉丁字母或核心指标数字 MAY 略收字距（如 `-0.015em`）；混排标题仅在符合条件的片段上设置，窄屏字号变小时恢复为 `0`。
- **4 项现代 CSS 排版微工艺**：
  1. **标题与段落折行均衡**：标题（`h1–h4`、卡片标题、空态标题）使用 `text-wrap: balance` 避免末行单字孤立；长段正文使用 `text-wrap: pretty` 改善末尾行视觉均衡（旧引擎自动无害降级）。
  2. **仅深色模式抗锯齿微调**：仅在 `html[data-theme="dark"]` 上设置 `-webkit-font-smoothing: antialiased; -moz-osx-font-smoothing: grayscale;`，避免暗底浅字在高分屏上发糊虚胖；浅色模式保持默认次像素渲染，MUST NOT 全局设置 `antialiased` 导致浅底小字发虚。
  3. **等宽数字与斜杠零**：表格数值列、KPI 指标、时间戳、版本号、IP 与代码编号启用 `font-variant-numeric: tabular-nums slashed-zero`（配合 `font-mono`），保证纵向位数对齐并明确区分 `0` 与 `O`。
  4. **中西文混排自动留隙（渐进增强）**：在正文与 `.prose` 阅读容器声明 `text-autospace: normal`（由支持引擎自动在中西文与数字交界处增加微隙，严禁在源文案里手敲硬空格硬拼，也不强依赖特定引擎）。
- **Windows 微软雅黑无 `500` 字重回退策略**：Windows 默认中文字体微软雅黑（Microsoft YaHei）通常仅内置 `400` 与 `700`，对 `font-weight: 500` 会回退至 `400`。项目可按需引入支持 `500` 权重的可变字体（控制子集加载体积）；在回退至系统微软雅黑的环境里，**MUST NOT 仅靠 `400` 与 `500` 字重差区分字段标签与正文**，而 SHOULD 组合使用 `text-muted` 色阶对比 + 明确上下间距（如 `4px`）+ `600` 分组标题来确保跨平台层级稳定。
- **选中高亮与滚动条细节**：
  - `::selection` SHOULD 声明 `background: var(--color-selected-bg); color: var(--color-text);`（或实心高亮下保证文字 WCAG ≥4.5:1），避免深色模式下默认选区遮蔽正文；
  - 内部滚动区域（`.main-scroll`、侧栏导航、表格容器与代码块）SHOULD 声明 `scrollbar-color: var(--color-control-border) transparent; scrollbar-width: thin;`，保留可见拖动条与足够可辨度，不得隐藏仍有溢出内容的滚动条。

### 4.2 克制动效与缓动曲线 [细化]

- **三档时长与三条缓动曲线分工**（消费 `tokens.css` 共享令牌，仅作状态过渡，不做炫技装饰动画）：
  - `--duration-fast`（`120ms`）：按钮/行 hover、active、focus、Popover/Tooltip 等高频微反馈；
  - `--duration-normal`（`180ms`）：常规对话框（Dialog）、折叠面板、Segmented 滑块与局部内容切换；
  - `--duration-slow`（`240ms`）：大面积容器位移，如 `480px` 抽屉（Drawer）、窄屏导航抽屉与大型弹层；
  - `--ease-out`（`cubic-bezier(0.22, 1, 0.36, 1)`）：元素**进入与展开**（干脆起步、轻柔落位）；
  - `--ease-in`（`cubic-bezier(0.4, 0, 1, 1)`）：元素**退出与收起**（利落退场）；
  - `--ease-standard`（`cubic-bezier(0.2, 0, 0, 1)`）：视野内**状态与位置变换**（如滑块平移、分栏过渡、指示器切换）。
- **减少动效同步归零**：`prefers-reduced-motion: reduce` 下，`tokens.css` 自动将 `--duration-fast`、`--duration-normal`、`--duration-slow` **三个时长令牌全部归为 `0ms`**；组件同步关闭非必要位移与骨架屏扫光闪烁，保留非动画进度文字与完整的开关、回焦逻辑。
- **即时按下，禁用缩放**：按钮在 `pointerdown` / `:active` 即时改变颜色或必要边界（2.0 已拉大 `surface-hover → surface-active` 光学步进），MUST NOT 使用 `scale()` 缩放。动作仍遵循原生按钮的激活时机，按下反馈不提前提交。
- **过渡可打断**：抽屉、弹层与折叠面板的过渡 MUST 可打断。打开途中按 `Escape` 应从当前呈现位置平滑关闭；中途切换触发器时立即转向新的目标状态，不能锁输入或等动画结束才响应。模态仍遵守 §9 的焦点约束与未保存保护。
- **空间对称与触发锚点**：进出沿同一空间路径，例如从右侧进入的抽屉沿右侧原路退出。Popover、Dropdown 和 Menu 的 `transform-origin` MUST 锚定触发元素相邻边缘；避让视口翻转后跟随实际弹出方向更新。
- **高频操作零逐行动画**：快捷键切换、表格连续多选、列表筛选与 Command Palette 实时过滤 MUST 即时更新选中态、焦点和结果，不逐行播放交错动画或等待过渡。需要异步获取数据时保持当前内容并显示进度。

## 5. 应用壳、导航与滚动

- MUST 固定应用壳在视口中（建议 `100dvh`，保留 `100vh` 回退），侧栏 `232px`、顶栏存在时 `56px`，主列 `min-width: 0`、`min-height: 0`。
- MUST 只由主内容拥有页面纵向滚动；侧栏不跟着主内容上下移动。导航项过多时允许侧栏**自身导航区**独立滚动，品牌和底部操作不动；`Master-Detail` 与 `Dense Data / Canvas` 内的分栏可各自独立滚动，但 `body` 始终不产生第二个页面纵向滚动条。
- MUST 只保留一个当前位置表达信源。侧栏当前项配页标题可以；同层级不要再加一行相同面包屑。只有真正多层路径且有返回价值时才使用面包屑，并移除重复位置标签。
- 当前导航 MUST 有 `aria-current`、单行导航选中态（`selected-bg` + `selected-fg`）与字重变化，不能只变色；导航项桌面 `36px`，触控 `44px`。折叠侧栏必须保留可访问名称。
- 页面只放一个主要操作组；组内最多一个实心主按钮。表单的主要提交操作在底栏，页头不重复一个同样强的提交按钮。表格批量操作为局部上下文组，与页级主要操作分层，避免同时抢主色。
- SHOULD 采用 grid/flex 固定轨道，而不是 `body` 和 `main` 同时滚动。表格横向滚动只在表格容器；冻结表头只相对该容器，不盖页头。

## 6. 按钮与交互目标 [修订]

| 类型 | 默认 / hover / active | 边界与用法 |
|---|---|---|
| 主按钮 | `primary` / `primary-hover` / `primary-active`，`primary-fg`（浅深统一 `#FFFFFF`） | 页级唯一主要组内的首要提交/创建；**浅深均不套 `control-border` 灰边补丁**（深色悬停提亮，可配 `inset 0 1px 0 #FFFFFF24` 顶部微高光） |
| 次按钮 | `surface` / `surface-hover` / `surface-active`，`text` | 取消、导出等次要操作；使用 `control-border` / `hover` / `active` 三态轮廓 |
| `ghost` | 透明 / `surface-hover` / `surface-active`，`text` | 行操作、工具栏与静默辅助操作；**默认无框且悬停/按下严禁弹出实线边框**，仅靠背景色反馈；不承担唯一且难找的主操作 |
| 文字按钮/链接 | `link` / `link-hover` / `link-active` | 低强调操作（同样无悬停实线边框）；导航跳转用 `<a>`，动作使用 `<button>` |
| 危险按钮 | `danger` / `danger-hover` / `danger-active`，`danger-fg`（浅深统一 `#FFFFFF`） | 破坏性确认；正文页优先次级危险文字（`danger-text`）或带 `danger-border` 样式，确认弹层才突出实心危险；**浅深统一白字绯红极性、深色悬停提亮、无灰边补丁** |

所有类型 MUST 有键盘 `:focus-visible`（默认 `2px` `focus`，`offset 2px`；增强偏好见 §13.1）、`disabled`、`loading` 状态。`loading` 保持原宽度，保留动作文字如「保存中…」，`aria-busy="true"`，防重复提交；不把每次异步都改成空白 spinner。`aria-disabled` 的自定义元素 MUST 同时阻止鼠标和键盘激活，原生 `<button>` 优先用 `disabled`。禁用原因应可在附近文字获得，不只在不可聚焦 tooltip 中。

尺寸：默认 `36px`、紧凑 `32px`、触控 `44px`（`Dense Data / Canvas` 预设下工具栏与次级按钮 MAY 默认使用 `32px`）；按钮字号均至少 `0.875rem`（14px），窄屏随正文到 `1rem`（16px）。图标按钮可见正方形 `36/32px`，触控点击区域 MUST ≥44×44px；图标尺寸不是点击区域尺寸。一般桌面目标至少 `24×24px`，行内紧凑动作间距至少 `8px`；触屏及 `pointer: coarse` 的所有常用交互区域 SHOULD `44×44px`，主要操作 MUST ≥44px（高密场景预设亦不得削弱）。不得把桌面全部按钮拉到 `48/56px`，也不得用 `32px` 覆盖触屏场景。

仅图标按钮 MUST 有可访问名称。默认使用 `aria-label`，已有可引用的文字标签可用 `aria-labelledby`，按钮内的读屏专用动作文字（`sr-only`）也可提供名称。Tooltip 仅补充说明。按钮不得嵌套链接，整行可点击时不得吞掉内部链接/复选框的键盘操作。按下态通过颜色及必要时边界变化表达，不做跳动缩放。

## 7. 表单、校验与固定底栏

- MUST 每个输入有真实关联的 `<label>`（`for`/`id` 或嵌套），placeholder 不代替标签；必填用可读「必填」说明和程序化 `required`，不能仅红星。
- 输入默认高 `36px`、`compact 32px`；触屏常用输入 `≥44px`、字号 `1rem`（16px）；`textarea` 最小 `96px`，允许纵向扩展。checkbox/radio 可见图形建议 `16–20px`，但标签连同图形构成完整点击区。
- 默认 `surface` / `text` / `control-border`；hover、active 边界同令牌；focus 可见；**占位文字使用独立不透明 `text-placeholder`（`opacity: 1`）**。只读保留值与 label 对比度；`disabled` 不提交的语义必须符合实际业务。
- 一行一字段为默认；桌面确有关联的短字段可两列，列间 `16px`。标签在上方，帮助说明在下方。长中文不固定高度截断，数值带单位说明。
- 校验 SHOULD 在失焦或提交后触发，输入中纠正已有错误；不要用户刚打第一个字就报错。**错误输入边界使用独立 `danger-border`**，配合 **`danger-text`** 错误图标与具体说明，设置 `aria-invalid`、`aria-describedby`；帮助和错误都有独立 `id`。
- 提交失败 MUST 保留所有输入，聚焦错误摘要或首个无效字段；服务端错误映射到字段，不能只 toast。提交成功在实际完成后反馈，不伪造成功。
- 表单结构 SHOULD 为「固定页头 / 可滚动字段区 / 非滚动底部操作条」三行 grid；底栏位于主内容列内，不跨过侧栏。固定高度不得遮住最后一个字段、错误或焦点；字段滚动区保留 `24px` 底部间距，触屏加 `env(safe-area-inset-bottom)`。
- 若采用 sticky 底栏，MUST 预留实际占用空间并验证键盘弹出、200% 缩放和窄屏换行。离开未保存表单应提示且可取消，不丢草稿。

## 8. 表格、筛选与分页

- 列表顺序 MUST 是页头 → 筛选/搜索 → 结果与批量动作 → 表格/窄屏卡片 → 分页。页头不放没有需求的统计卡。
- 表格基础行高 `40px`（`--table-row-h`）是单行**最小高度**，多行内容自然增高（`Dense Data / Canvas` 显式开启高密模式时行高不低于 `36px` 且多行仍自然撑开）；表头 `40px`（可用 `surface-subtle` 轻底区隔）。单元格左右 `12px`，文字 `0.875rem / 1.5714`（14/22px），垂直居中；数字右对齐并启用 `tabular-nums slashed-zero`、文本左对齐、状态用一致位置。
- MUST 使用语义 `<table>` / `<th>` / `<td>`、`<caption>` 或关联标题，排序表头是可聚焦按钮并有 `aria-sort`；checkbox 有「选择某条记录」名称。不要随意加 `role="grid"` 承担未实现的复杂键盘协议。
- 重要名称/标识不应无提示省略；长文本 MAY 截断，但可聚焦展开或详情可读。行 hover 使用 `surface-hover`，**行选中采用 §3.1 多层级选中态（低饱和 `selected-bg` + 起始侧 `2–3px` `focus` 指示条，保留内部 `text` / `text-muted` 与状态徽标独立色阶）**，勾选框和计数同步。
- 筛选 SHOULD 有明确「应用/重置」或文档化的即时更新策略；搜索带防抖时说明加载，Enter 可提交。筛选改变回到第 1 页，保留筛选输入；清空只清筛选，不删数据。
- 分页 MUST 有结果总数（确实已知时）、当前页、上一页/下一页，末页禁用正确。页容量默认 20，可选 20/50/100；未知总数显示「已加载 N 条」而不编造总数。
- 刷新/换页保留容器高度与筛选；加载不把整个应用清空。批量操作先明确选中范围，跨页选择必须说明数量。
- 窄屏优先保留名称、状态、关键值和操作，次字段转详情；若业务需要横向对照，可局部横滚并给提示。禁止整个应用横滚。

## 9. 弹窗、抽屉与反馈

- Dialog 默认 `max-width: 560px`（`--dialog-max`）、距视口至少 `16px`；抽屉默认 `480px`（`--drawer-w`）、窄屏最大 `100%`；内容过高时仅弹层内容滚动，标题/操作仍可到达。弹层圆角 `12px`（`--radius-card`），使用 **`surface-elevated` + `shadow-overlay`**（深色自带环境影与顶部 `1px` 微亮内高光，与 `surface` 形成明确景深分离）。
- 进出动效消费 `--duration-normal`（Dialog/Popover）与 `--duration-slow`（480px 抽屉），配合 `--ease-out`（进入）与 `--ease-in`（退出），且可随时打断（§4.2）。
- MUST 有可访问标题、必要描述、关闭按钮；模态开启后焦点移入、Tab 不逃出、背景 `inert`、关闭后回到触发点。`Escape` 默认可关闭，未保存内容先确认；破坏操作初始聚焦取消或说明，不直接聚焦确认删除。
- 确认文案说清对象/数量/可恢复性，按钮用「删除记录」而非仅「确定」。危险行为不依靠红色作唯一提示。
- Popover/menu 的触发器状态、方向键/Enter/Escape 语义按所用可访问原语实现；MUST 不自造不完整焦点管理。
- Toast 放应用内容边缘，不遮关键操作；成功/普通消息 SHOULD 约 5 秒且可关闭，持久错误必须在内容区保留。一般反馈 `aria-live="polite"`，紧急且必要错误才用 `assertive`，不对整个表格逐格播报。
- Tooltip 鼠标和键盘都可触发，不能承载唯一操作、字段错误或关键业务说明。

## 10. 页面模板与高频组件契约 [沿用 + 细化]

本章完整保留 `10.1`–`10.4` 四类基础页面模板编号，并按 2.0 场景预设（§1.1）新增 `10.5`–`10.10` 高频组件与现代页面模板契约。

### 10.1 列表

适用于 `Console / Workbench`（默认）与 `Dense Data / Canvas`（高密数据表）。页标题 `24px` 与短描述、右侧唯一主要操作组；下方筛选工具栏、表格、分页。数据行只保留与决策有关的字段与静默 `ghost` 行操作。示例场景可为「主机资源」列表：名称、IP、状态、位置、更新时间；此处仅为示例，各项目按实际数据建模。

### 10.2 详情

适用于 `Console / Workbench`（长文与情报阅读详情见 §10.6）。页头为对象名、状态和一个主要动作组；内容按基本信息、关联数据、操作记录等真实领域分组。字段 label 使用 `text-muted`，值使用 `text`，空值显示「—」并可区分「未配置」与零值「0」。桌面两列字段，窄屏一列。返回入口在确有上层上下文时提供，不重复一整套导航。

### 10.3 新建/编辑表单

适用于 `Console / Workbench`。标题与必要说明；内容按任务分组，宽度建议 `≤800px`（`--form-max`）；滚动字段区；底部主内容边界内固定操作条：取消 + 保存。表单错误以 `danger-border` + `danger-text` 留在对应字段，成功后按项目流程导航或显示闭环完成反馈。

### 10.4 总览

适用于 `Console / Workbench` 与 `Dense Data / Canvas`。最多建议 2–4 个真正可行动的中性指标块（数值启用 `tabular-nums slashed-zero`），配待办/最近变化/异常列表；指标要有统计口径和时间范围。状态色仅用于异常含义，不把每个 KPI 做不同颜色。不为填满屏幕虚构图表或指标。

### 10.5 Tabs 与 Segmented Control [细化]

跨全部三种场景预设通用。

- **语义分工**：`Tabs` 用于切换同级内容面板，使用原生语义或 WAI-ARIA `role="tablist"` / `role="tab"` / `role="tabpanel"`，完整关联 `aria-selected`、`aria-controls` 与 `aria-labelledby`；`Segmented Control` 用于 2–5 个互斥视图或筛选态的紧凑单选切换（如「全部 / 进行中 / 已归档」），使用 `role="radiogroup"` + `role="radio"` / `aria-checked` 或 `tablist` 语义。
- **视觉与令牌**：
  - `Tabs`（下划线式）：未选中项文字用 `text-muted`，悬停切换 `text`（可配轻 `surface-hover` 背景，**无悬停边框**）；激活项使用 `text` 或 `selected-fg` + `500` 字重 + 底部 `2px` `primary` / `focus` 指示条；轨底以单条 `1px` `border` 分隔。
  - `Segmented Control`（轨道滑块式）：外轨道使用 `surface-subtle`（圆角 `--radius-control`，内边距 `2–3px`，不加厚重外框）；活动滑块使用 `surface`（在抬升浮层内可用 `surface-elevated`）+ `text` + **`shadow-sm`**，平移过渡使用 `--duration-normal` + `--ease-standard`（`prefers-reduced-motion` 下归零）；高度遵循 `36px` 或 `32px` 紧凑态（粗指针主要切换目标 `≥44px`）。
- **键盘导航**：采用 roving `tabindex`——`Tab` 进出整个控件组，左右方向键（纵向 Tab 用上下键）与 `Home`/`End` 移动焦点并同步激活（或按 `Enter`/`Space` 激活）；不可将无语义 `<div>` 仅绑点击事件伪造为 Tab。

### 10.6 Master-Detail 分栏阅读 [细化]

典型搭配 `Editorial / Reading`（阅读与情报分析）或 `Console / Workbench` / `Dense Data / Canvas`。

- **结构与双栏滚动**：在固定应用壳内将主列拆为左侧列表栏（如 `280–360px`，高密场景可支持键盘可达的拖拽调宽）与右侧详情/阅读栏（`minmax(0, 1fr)`），两栏各自独立纵向滚动，`body` 始终不产生双滚动条；两栏间以单条 `1px` `border` 分隔，不使用嵌套卡片框。
- **多层级选中态**：左侧列表项消费 §3.1 **多层级选中态**（低饱和 `selected-bg` + 起始侧 `2–3px` `focus` 指示条 + 保留标题 `text`、摘要与时间 `text-muted`、状态徽标与未读标识四层层级），键盘上下键或快捷键切换即时生效，无逐行过渡动画。
- **阅读容器排版（联动 `Editorial / Reading`）**：右侧承载长文、文档或研报分析时，正文包裹于 `.prose` 容器：`0.9375rem–1rem / 1.75`（15–16px、行高 1.75）、**`max-width: 65ch`**（约 35–42 汉字/行），具备清晰的 `h1–h4` 层级（标题允许经批准衬线体混排，中文仍 `letter-spacing: 0`）、`blockquote`（起始侧 `3px` `border` / `focus` 线配 `surface-subtle` 轻底）、代码块（§10.10）及可聚焦跳转与回焦的 citation 上标脚注；AI 摘要或译文块消费 `ai-*` 令牌并遵循 §16。
- **窄屏回退**：视口宽度 `<1024px` 或 `<768px` 空间不足时自动退回单列「列表 → 详情」视图，详情顶部提供明确「返回列表」按钮，返回后恢复列表原滚动位置与原焦点项。

### 10.7 Settings 分组设置页 [细化]

适用于 `Console / Workbench`。

- **分组与对齐**：主体内容宽建议 `≤800px`（`--form-max`），可选左侧/顶部单一分区导航（遵守位置去重原则）。按功能域分组，每组包含 `title-sm`（`1rem / 1.5`、`600`）组标题 + 一行 `text-muted` 说明 + 设置项列表；组间用 `24px`（`--space-5`）留白或单条 `border` 分隔，严禁每个设置项套一层边框卡片。桌面单条设置项采用左侧「标签 + 简短说明」与右侧控件对齐排布，控件顶对齐或与标签首行基线对齐，窄屏自然折为上下单列。
- **保存与即时生效语义**：MUST 清晰区分两类设置并保持动词闭环——① **即时生效项**（如浅深主题、偏好开关）：切换后立即持久化，在控件旁或独立状态区以 `aria-live="polite"` 轻提示「已保存」，失败时自动回滚状态并说明原因；② **批量提交分组/整页表单**：采用 §7 底部操作条（「取消 / 重置」+「保存修改」），有未保存变更时清晰提示并在离开前确认，避免同一页面混用不明的半自动保存。
- **危险操作区**：重置、注销或删除工作区等不可逆项置于页面最末独立危险分区，正文区使用次级危险入口（`danger-text` / `danger-border`），点击后在确认弹窗中按 §9 执行二次确认。

### 10.8 Auth 登录与迎宾页 [细化]

独立无侧栏壳，仍 MUST 完整遵守不可妥协内核。

- **干净居中卡片**：采用纯净 `bg` 画布居中展示单张认证卡片（宽 `360–440px`，`surface` 背景 + 单层 `1px` `border` + `radius-card` `12px`）；**零装饰渐变背景、零玻璃拟态、零无信息增量的营销大数字 Hero**。
- **品牌与主题切换**：卡片顶部展示已批准的产品标识或纯文字名称（§2.1）与唯一 `<h1>` 任务标题（如「登录」）；页面角落提供键盘可达的浅/深主题切换按钮，确保浅深两套主题下品牌标识、表单控件与链接全部通过双指标对比度。
- **表单校验与键盘可达**：遵循 §7 全部表单契约——真实 `<label>`、独立 `text-placeholder`、`danger-border` + `danger-text` 校验反馈、失败保留已填账号、密码显隐按钮具备动态可访问名称（「显示密码」/「隐藏密码」）、正确配置 `autocomplete`（如 `username` / `current-password` / `one-time-code`）、`Enter` 提交且 `loading` 态防重复提交；单页仅一个实心主按钮，忘记密码与第三方登录退居次级链接或次按钮。

### 10.9 Command Palette (⌘K) [细化]

跨全部三种场景预设通用。

- **模态壳与定位**：支持快捷键 `⌘K` / `Ctrl+K`（非输入态可选 `/`）与页面内静默搜索触发按钮打开；采用 `role="dialog"` + `aria-modal="true"`，消费 `surface-elevated` + `shadow-overlay` + `overlay` 遮罩，宽 `560–640px`、采用顶部固定偏移定位（距视口顶部约 `12–18vh`）避免列表高度随过滤结果跳动，结果区限高并内部独立滚动。
- **焦点锁与实时过滤**：打开即聚焦顶部搜索框（`role="combobox"`、`aria-expanded="true"`、`aria-controls` 与 `aria-activedescendant`），锁定 Tab 焦点并置背景 `inert`。输入关键词时**实时过滤结果，严禁逐行播放入场或交错动画**（§4.2）；结果按逻辑分组（分组头用 `text-muted`），无匹配时展示清晰空态及重置提示。
- **键盘导航与退出语义**：`ArrowDown` / `ArrowUp` 循环移动当前高亮项（采用 `selected-bg` + `selected-fg` 或起始侧 `focus` 指示条，并自动滚入视口），`Enter` 执行当前命令或进入子层级（子层级支持 `Backspace` 返回），`Escape` 关闭面板并将焦点归还触发元素；底部可选 `surface-subtle` 单行快捷键提示条。触屏下支持直接点选与可见关闭按钮。

### 10.10 代码块与形态化 Skeleton [细化]

跨全部三种场景预设通用。

- **行内代码与代码块**：
  - 行内代码与短编号使用 `font-mono`、`code-bg` 底色、可选 `1px solid var(--color-code-border)`、圆角 `4–6px`、正文 `text`；
  - 多行代码块采用 `code-bg` 底色 + `1px solid var(--color-code-border)`（结构装饰边线）+ `radius-control`（`8px`）；顶部工具条左侧以 `text-muted` 标示语言或文件名，右侧放置静默 `ghost`「复制」按钮（具可访问名称，点击后以动词闭环切为「已复制」约 2 秒并通过 `aria-live="polite"` 轻播报）；超长代码行仅在代码块容器内局部横向滚动，不撑破外层布局；如启用语法高亮，须在浅深 `code-bg` 上分别核验对比度。
- **形态化 Skeleton（骨架屏）**：
  - 用于初次加载已知布局结构的内容区块（列表行、卡片、详情字段、分栏阅读区），**不清空应用壳导航，不用整页大旋转圈代替结构占位**；
  - 形状与高度 MUST 贴合真实内容的标题、段落行数、头像/图标与控件尺寸，降低内容就绪后的布局偏移；
  - 视觉消费 **`skeleton-bg`**（静态底色）与 **`skeleton-highlight`**（低幅度克制扫光）；外层区块设 `aria-busy="true"`，占位图形设 `aria-hidden="true"`，并配一条读屏可读的加载阶段说明；
  - **`prefers-reduced-motion: reduce`** 下 MUST 关闭所有闪烁与扫光动画，仅以静态 `skeleton-bg` 色块和文字进度呈现。

## 11. 空、加载、错误、权限与长内容

| 状态 | MUST 呈现 | 操作 |
|---|---|---|
| 首次无数据 | 对象名与简短解释 | 有权限时提供首次创建 |
| 筛选无结果 | 保留筛选条件，说明没有匹配项 | 清空/调整筛选 |
| 初次加载 | 对应内容区形态化 Skeleton（§10.10）或进度，`aria-busy="true"` | 不清空导航、不整页闪白 |
| 后台刷新 | 保留旧数据并标记刷新中 | 可取消或重试，避免重复点击 |
| 读取失败 | 原因/可理解消息、数据是否可能过期 | 重试；保留筛选与已填信息 |
| 无权限 | 说明需要的权限，不暴露受限数据 | 返回或申请权限（真实存在时） |
| 离线 | 显示离线及缓存时间（确有缓存时） | 恢复后重试；不伪装已保存 |
| 局部失败 | 只替换失败区块 | 单区重试，其他区域可继续 |

MUST 测试长产品名、长中文标题、无空格编号、0/1/大量行、缺失值。布局使用 `min-width: 0` 和可控换行；不得靠 `overflow: hidden` 隐藏关键字段或错误。

## 12. 响应式与输入方式

[细化] 以下为布局参考断点，按内容溢出提前调整；不绑定特定 CSS 框架。

| 可用宽度 | 导航/布局 | 排版与控件 |
|---|---|---|
| `≥1200px` | `232px` 侧栏，主内容最多 `1440px`；详情可双列；`Master-Detail` 可并排分栏 | 默认正文 14/22、常规 `36px`；`Editorial` `.prose` 保持 `max-width: 65ch`；`Dense Canvas` 工具栏可用 `32px` |
| `768–1199px` | 空间不足折叠侧栏为可关闭抽屉；工具栏换行；分栏视宽度退回单列 | 不缩字硬塞；按输入设备调整目标 |
| `<768px` | 固定顶栏 + 抽屉导航，正文单列，页面 padding `16px` | 正文/输入 16/24，主要操作 `≥44px` |

MUST 在 `1440`、`1024`、`768`、`390px` 和 `320 CSS px` 宽测试；200% 缩放不重叠、键盘可达；400%/320px 的重排测试允许需要二维对照的数据表局部横滚，其他内容不丢失。粗指针（`pointer: coarse`）即使在宽屏也按触控目标处理（主要操作 `≥44×44px`）。菜单不能只靠 hover；触屏点开后可关闭。软键盘出现后保存按钮和当前字段必须可到达；底栏换行时不截文案。

## 13. 键盘、焦点与无障碍门槛 [修订]

- MUST 先用原生语义元素；表单标签真实关联，`button` 的 `type` 明确。提供跳到主内容链接，`main`/`nav`/`header` 等地标清楚。
- Tab 顺序与视觉顺序一致，不用正 `tabindex`；链接/按钮有可读名称，悬停操作也可经聚焦或常驻菜单找到。
- `:focus-visible` 不能全局取消；轮廓不被 `overflow` 或 sticky 底栏遮挡。任何被脚本移动的焦点说明原因，关闭弹层恢复焦点。
- **WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标对比度门禁**：
  - **WCAG 2.x（法定相对亮度下限）**：所有计划文字、按钮标签、链接、状态说明与不透明占位文字 **`≥4.5:1`**（大字常规 ≥24px、粗体 ≥18.67px 法定下限 ≥3:1，本规范计划内全部文本组合均以 `≥4.5:1` 验收）；必要图标、必要控件轮廓（`control-border` 三态）、焦点指示（`focus`）、错误边界（`danger-border`）、实心主/危/状态块对容器表面以及图表必要图形对容器表面 **`≥3.0:1`**；`prefers-contrast: more` 高对比轮廓对全部中性表面 **`≥4.5:1`**。
  - **W3 APCA (`0.0.98G-4g`)（人眼感知可读下限，按 `|Lc|` 判定）**：弥补 WCAG 2.x 在深色极性下的感知盲区，与 WCAG 2.x 同时通过方为合格——
    - **常规正文**（`text` 对中性表面、`selected-bg`、`code-bg`、`ai-subtle`）：**`|Lc| ≥ 75`**；
    - **次要文字、链接、按钮标签、单行选中、状态徽标与 AI 来源徽标**（`text-muted`、`link*`、`primary-fg`/`danger-fg`/`*-fg`、`*-on-subtle`、`*-text`、`selected-fg`、`ai-text`）：**`|Lc| ≥ 60`**；
    - **独立占位文字**（`text-placeholder` 对中性表面）：**`|Lc| ≥ 45`**；
    - 非文本轮廓与图形仍以 WCAG 2.x 作门槛判定，同时记录 APCA `Lc` 供观测。
- 纯结构装饰边线（`border`、`code-border`、`ai-border`）与真正禁用控件（`disabled-*`）为例外；不得把必要控件轮廓归作装饰绕过要求。
- 颜色不单独传意，状态有文字，错误有说明，选中有程序化状态与形状/指示条/字重/勾选。动画尊重 `prefers-reduced-motion`；高对比 `forced-colors` 下保留系统轮廓，不能只靠 `box-shadow`。
- tokens 的机器双指标计算不是整站无障碍认证。MUST 补做实际渲染、字体、缩放、焦点、读屏和业务流程检查。

### 13.1 三种用户偏好信号 [修订]

| 信号 | 实施与验收 |
|---|---|
| `prefers-reduced-motion: reduce` | `tokens.json` / `tokens.css` 将 `--duration-fast`、`--duration-normal`、`--duration-slow` **同步归零（`0ms`）**。组件关闭非必要位移、过渡与 Skeleton 扫光闪烁，以静态色块和文字展示进度，检验零时长时仍可正常打开、关闭与回焦。 |
| `forced-colors: active` | 允许系统配色接管表面、文字和控件；保留实体边框与系统色焦点轮廓。仅靠阴影（`shadow-sm`/`shadow-overlay`）或背景色差的控件须补可见轮廓。 |
| `prefers-contrast: more` | 已纳入 `tokens.json` `media` 与 `tokens.css` 双向真源：浅色三态边界增强为 `control-border` `#475569` → `control-border-hover` `#334155` → `control-border-active` `#0F172A`，深色增强为 `#94A3B8` → `#CBD5E1` → `#F1F5F9`（纯石板灰零色相漂移）；`focus-width` 增至 `3px`，`focus-offset` 保持 `2px`。三态在全部 6 级中性表面上均 `≥4.5:1` 且严格单调递增（`active > hover > default > 基线 default`），消除高对比下 hover 退化。 |

三种偏好可同时生效。组合检查时保留系统配色、可见轮廓、增强焦点与静态文字进度，用户保存的浅深主题选择继续生效。

## 14. 工程接入、主题与扩展

1. AI MUST 先读当前项目规则、此文件、现有组件和页面路由；开工前明确声明本次选用的**场景预设**（`Console / Workbench`、`Editorial / Reading` 或 `Dense Data / Canvas`）、组件/页面映射、差异、品牌参数及是否涉及 `--brand` 覆写，再实施授权范围内的变更。
2. 优先复用已有设计组件；语义组件封装 Button/Input/Table/Dialog/Tabs/Command Palette 等状态。推荐 React + TypeScript + shadcn/ui + Tailwind 作为新项目候选，不锁框架或包版本；Vue、Svelte 等按同一语义实现，不为换肤迁移框架。
3. 完整包可 `@import` 同版本 `tokens.css`，由 `html[data-theme="light"|"dark"]` 驱动唯一主题真源。首次主题采用用户保存选择，否则参考系统偏好；渲染前尽早设置 `data-theme` 以避免主题闪烁，持久化失败不得破坏页面。
4. `tokens.css` 只定义变量，不修改 CSS reset。项目 MUST 自行给 `body` 与组件绑定 `font`、颜色、字号（`rem` + 无单位行高）和尺寸，不能以为导入变量文件即已完成组件落地。窄屏与粗指针尺寸由组件样式消费 `--control-h-touch`，不能只改颜色。
5. 已有 `.dark` 体系 MUST 把它与 `html[data-theme="dark"]` 统一为单一主题真源（Tailwind CSS v4 见 §14.2），不维护两套分叉状态。
6. 语义映射边界：`--border` 仅映射装饰分割线 `var(--color-border)`；输入框、次按钮、checkbox 等必要边界 MUST 显式消费 `var(--color-control-border)` 及其 hover/active 态；占位文字映射 `var(--color-text-placeholder)`；错误输入边界映射 `var(--color-danger-border)`，独立错误文案映射 `var(--color-danger-text)`；弹层表面映射 `var(--color-surface-elevated)` + `var(--shadow-overlay)`；AI 徽标与草稿容器映射 `var(--color-ai-*)`。不要依赖第三方库自动派生颜色后未经实算验收。
7. 产品差异写入项目 `brand-overrides.css` 和 `project-brand.json`，记录批准依据、版本并通过 `python3 validate.py --brand <path>` 校验（见 §14.3）；组件内部不直接覆盖全局设计语言。新增自定义 token 需写明语义、浅深值、用途、合法组合与实算结果。
8. MUST 完成 `CHECKLIST.md` 后报告改动文件、受影响路由、所选场景预设、使用的 token、机器与浏览器测试结果、同路由同数据浅深截图及未完成项。文档更新与实现偏差必须明确，不宣称尚未验证的「全站统一」。

### 14.1 无框架绑定的壳布局参考

```css
/* 类名仅示意；真实项目沿用自身命名。 */
.app-shell { height:100vh; height:100dvh; display:grid;
  grid-template-columns:var(--sidebar-w) minmax(0,1fr); overflow:hidden; }
.main-column { min-height:0; min-width:0; display:grid; grid-template-rows:auto minmax(0,1fr); }
.main-scroll { min-height:0; min-width:0; overflow:auto; }
.form-page { min-height:0; display:grid; grid-template-rows:auto minmax(0,1fr) auto; }
.form-fields { min-height:0; overflow:auto; padding-bottom:var(--space-5); }
.form-actions { background:var(--color-surface); border-top:1px solid var(--color-border);
  padding:12px 16px calc(12px + env(safe-area-inset-bottom)); }
:focus-visible { outline:var(--focus-width) solid var(--color-focus); outline-offset:var(--focus-offset); }
@media(max-width:767px) { .app-shell { grid-template-columns:minmax(0,1fr); } }
```

此示意仅展示轨道关系；项目 MUST 实现窄屏抽屉、地标、控件绑定及本文完整规则，不将示意当成完整组件。

### 14.2 Tailwind CSS v4 权威接入指南（含 v3 / shadcn 兼容提示） [细化]

采用 Tailwind CSS v4 的项目 MUST 通过 `@custom-variant dark` 将 `dark:` 变体直接绑定到 `html[data-theme="dark"]` 唯一真源，并使用 `@theme inline` 把语义工具类映射到 `tokens.css` 的动态 CSS 自定义属性（**MUST 保留 `inline` 关键字**，使工具类直接输出 `var(--color-*)` 并在切主题时实时响应；省略 `inline` 会向 `:root` 重复生成同名变量导致自引用循环）：

```css
@import "tailwindcss";
@import "./docs/frontend-standard/tokens.css";
/* 可选：经 --brand 校验通过的品牌覆写，置于 tokens.css 之后 */
/* @import "./brand-overrides.css"; */

@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));

@theme inline {
  /* 表面与中性文字 */
  --color-bg: var(--color-bg);
  --color-surface: var(--color-surface);
  --color-surface-subtle: var(--color-surface-subtle);
  --color-surface-elevated: var(--color-surface-elevated);
  --color-surface-hover: var(--color-surface-hover);
  --color-surface-active: var(--color-surface-active);
  --color-border: var(--color-border);
  --color-text: var(--color-text);
  --color-text-muted: var(--color-text-muted);
  --color-text-placeholder: var(--color-text-placeholder);

  /* 主操作、选中、焦点、链接与必要轮廓 */
  --color-primary: var(--color-primary);
  --color-primary-hover: var(--color-primary-hover);
  --color-primary-active: var(--color-primary-active);
  --color-primary-fg: var(--color-primary-fg);
  --color-selected-bg: var(--color-selected-bg);
  --color-selected-fg: var(--color-selected-fg);
  --color-focus: var(--color-focus);
  --color-link: var(--color-link);
  --color-link-hover: var(--color-link-hover);
  --color-link-active: var(--color-link-active);
  --color-control-border: var(--color-control-border);
  --color-control-border-hover: var(--color-control-border-hover);
  --color-control-border-active: var(--color-control-border-active);
  --color-disabled-bg: var(--color-disabled-bg);
  --color-disabled-fg: var(--color-disabled-fg);
  --color-disabled-border: var(--color-disabled-border);
  --color-overlay: var(--color-overlay);

  /* 代码、骨架屏与 AI 语义 */
  --color-code-bg: var(--color-code-bg);
  --color-code-border: var(--color-code-border);
  --color-skeleton-bg: var(--color-skeleton-bg);
  --color-skeleton-highlight: var(--color-skeleton-highlight);
  --color-ai-subtle: var(--color-ai-subtle);
  --color-ai-border: var(--color-ai-border);
  --color-ai-text: var(--color-ai-text);

  /* 状态语义（含独立错误边界） */
  --color-success: var(--color-success);
  --color-success-fg: var(--color-success-fg);
  --color-success-subtle: var(--color-success-subtle);
  --color-success-on-subtle: var(--color-success-on-subtle);
  --color-success-text: var(--color-success-text);
  --color-warning: var(--color-warning);
  --color-warning-fg: var(--color-warning-fg);
  --color-warning-subtle: var(--color-warning-subtle);
  --color-warning-on-subtle: var(--color-warning-on-subtle);
  --color-warning-text: var(--color-warning-text);
  --color-danger: var(--color-danger);
  --color-danger-hover: var(--color-danger-hover);
  --color-danger-active: var(--color-danger-active);
  --color-danger-fg: var(--color-danger-fg);
  --color-danger-subtle: var(--color-danger-subtle);
  --color-danger-on-subtle: var(--color-danger-on-subtle);
  --color-danger-text: var(--color-danger-text);
  --color-danger-border: var(--color-danger-border);
  --color-info: var(--color-info);
  --color-info-fg: var(--color-info-fg);
  --color-info-subtle: var(--color-info-subtle);
  --color-info-on-subtle: var(--color-info-on-subtle);
  --color-info-text: var(--color-info-text);

  /* 图表序列 */
  --color-chart-1: var(--color-chart-1);
  --color-chart-2: var(--color-chart-2);
  --color-chart-3: var(--color-chart-3);
  --color-chart-4: var(--color-chart-4);
  --color-chart-5: var(--color-chart-5);
  --color-chart-6: var(--color-chart-6);

  /* 字体、圆角、分主题阴影与缓动曲线 */
  --font-sans: var(--font-sans);
  --font-mono: var(--font-mono);
  --radius-control: var(--radius-control);
  --radius-card: var(--radius-card);
  --radius-badge: var(--radius-badge);
  --shadow-card: var(--shadow-card);
  --shadow-sm: var(--shadow-sm);
  --shadow-overlay: var(--shadow-overlay);
  --ease-out: var(--ease-out);
  --ease-in: var(--ease-in);
  --ease-standard: var(--ease-standard);
}
```

接入要点与旧版兼容提醒：
- `@theme inline` 映射后，业务组件可直接消费语义工具类（如 `bg-surface`、`bg-surface-elevated`、`text-text-muted`、`placeholder:text-text-placeholder placeholder:opacity-100`、`border-control-border`、`border-danger-border`、`bg-ai-subtle text-ai-text border-ai-border`、`shadow-overlay`），禁止在业务代码中直接使用 Tailwind 内置色板类（如 `bg-blue-600`、`text-slate-500`、`border-gray-200`）。
- **Tailwind CSS v3 / shadcn/ui 旧模板兼容提示**：本规范变量为完整 sRGB HEX/HEX8，shadcn 别名须直接指向完整颜色值（如 `--background: var(--color-bg); --foreground: var(--color-text); --input: var(--color-control-border); --ring: var(--color-focus); --destructive: var(--color-danger);`），**严禁再包裹 `hsl(var(--...))`**；旧版基于三通道数值的模板接入时 MUST 同步改写消费表达式，不混用 HEX / OKLCH / HSL 通道。

### 14.3 品牌覆写与 `--brand` 官方校验流程 [细化]

当项目经批准需要覆写主色、选中色或链接色等品牌变量时，MUST 采用集中覆写文件并通过 `validate.py --brand` 完成双指标实算，严禁在组件内零散覆盖颜色：

1. **编写覆写文件（二选一或双向同步记录）**：
   - **样式覆写 `brand-overrides.css`**（在 `tokens.css` 之后引入，支持 `:root` / `html[data-theme="light"]` / `[data-theme="dark"]` 与 `@media (prefers-contrast: more)` 块，所有颜色须为完整 6 位 `#RRGGBB`，仅 `overlay` 允许 `#RRGGBBAA`）：
     ```css
     :root, html[data-theme="light"] {
       --color-primary: #1D4ED8;
       --color-primary-hover: #1E40AF;
       --color-primary-active: #1E3A8A;
       --color-link: #1D4ED8;
     }
     html[data-theme="dark"] {
       --color-primary: #2968EE;
       --color-primary-hover: #2F6DF1;
       --color-primary-active: #2C6BEF;
       --color-link: #93C5FD;
     }
     ```
   - **品牌配置 `project-brand.json`**：在 `themeOverrides`（或 `themes` + 可选 `media["prefers-contrast: more"]`）中登记相同覆写，并补齐 `overrideApprovalReference` 与 `assetLicenseReference`。
2. **执行官方只读校验**（自动与基线 `tokens.json` 合并后实算全套 382 组 WCAG 2.x + W3 APCA 对比度及高对比单调性，不改写基线报告）：
   ```bash
   python3 validate.py --brand path/to/brand-overrides.css
   python3 validate.py --brand path/to/project-brand.json --json
   ```
   退出码 `0` 表示全部通过；`1` 表示存在 WCAG、APCA、高对比单调性或 HEX 格式失败项（输出详细失败清单）；`2` 表示文件缺失或语法错误。覆写未通过 `--brand` 校验前 MUST NOT 合入上线。

## 15. 验收与版本维护

- MUST 浅深主题都覆盖本单所涉页面模板（基础四类及适用的 `10.5`–`10.10` 组件），至少补齐 empty/loading/error/permission；检查默认、hover、active、focus、disabled、loading、单行/多层级 selected 与 invalid。
- MUST 验证滚动时侧栏/顶栏位置不变、底栏不遮字段、当前位置不重复、边框预算与静默默认态合规、场景预设密度与行宽合规、触控主要操作 `≥44px`、正文未被压到 `12px`。
- MUST 提供相同数据、相同路由、相同视口的浅深截图作对照；截图记录视口/缩放/主题/状态，不仅给截图说「已完成」。
- 机器校验使用包内 `validate.py`，校验 JSON/CSS/文档表格与 `media` 真源一致性、382 组预定义 WCAG 2.x + APCA 颜色组合、高对比单调性及基础尺寸（品牌覆写使用 `validate.py --brand <path>`）；它不执行 DOM/浏览器测试，不代替人工验收。
- **2.0 为当前建议基线**。产品名/正式 logo、品牌资产路径、项目专属文案与字段属于可配置项，不阻塞采用。新增品牌覆盖、组件变体或密度变化 SHOULD 升版本并保留差异记录。
- 从 `SKILL.md` 进入 Implement 模式实施，或进入 Design Review 模式独立只读验收。对照 `references/code-audit.md` 检索业务源码审计规则，以计算样式、可访问名称或交互复现核实，再按 `CHECKLIST.md` 记录。

### v1.0 相对静态 demo 的明确修订

1. 分离装饰 border 和必要 control-border；浅色 #64748B、深色 #94A3B8，包含 hover/active。
2. 添加固定 hover/active/disabled/focus 语义，不再由 AI 随意 color-mix 派生。
3. placeholder 使用完整 text-muted 不降透明度；状态正文与实心填色分离。
4. 深色实心按钮加可辨轮廓；焦点环通过中性间隙与实心隔离。
5. 浅色 active 表面采用 #EDF2F7，保证链接与成功说明在按下背景上仍达到正文4.5:1。
6. 补全响应式、44px触控、表单底栏占位、键盘及 VI 参数边界。

### v1.1 相对 v1.0 的增量修订

- §2.5 统一入口到结果的动词，按影响与可逆性选择撤销或确认，并裁减缺乏信息的装饰。
- §4 与 §13 补齐光学排版、可打断动效与三种用户偏好下的呈现。基础颜色表和共享尺寸继续适用。
- §16 给出生成内容的来源标注、进度、中止和版本恢复、高风险写入确认以及手动替代路径。

### v2.0 相对 v1.1 的核心升级

- **多产品模态架构（§1.1、§10）**：确立「不可妥协内核 + 三种官方场景预设（`Console / Workbench`、`Editorial / Reading`、`Dense Data / Canvas`）」，保留 `10.1`–`10.4` 编号并新增 `10.5`–`10.10`（Tabs/Segmented Control、Master-Detail 分栏阅读、Settings、Auth、Command Palette、代码块与形态化 Skeleton）。
- **光学色板 2.0 与单一真源扩展（§3、§4、§13）**：100% 保留既有 52 个颜色键与共享键；收敛 `control-border` 至 `3.85:1 / 3.87:1` 甜区；建立深色三级表面阶（`bg → surface → surface-elevated`）并拉大 `surface-hover → surface-active` 步进；统一浅深实心主/危按钮纯白字与深色提亮悬停并取消灰边补丁；新增 11 个语义色（`surface-subtle`、`surface-elevated`、`text-placeholder`、`danger-border`、`code-bg/border`、`skeleton-bg/highlight`、`ai-subtle/border/text`）、分主题阴影（`shadow-card/sm/overlay`）、4 个动效令牌（`duration-slow`、`ease-out/in/standard`）与 `media` 偏好真源；`font-mono` 修正顺序，字号/行高升级为 `rem` 与无单位数值。
- **品味防线、排版微工艺与双指标门禁（§2.5、§3.1、§4、§6、§13）**：新增边框预算与静默默认态（严禁套娃卡片与 ghost 悬停边框）；区分单行导航选中与多层级列表/卡片选中；明确 Badge 契约与 `12px` 边界，补齐 4 项现代 CSS 排版微工艺、Windows 微软雅黑无 `500` 字重回退策略及 `::selection`/`scrollbar-color` 细节；升级为 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标校验与 `prefers-contrast: more` 三态严格递增边界。
- **工程接入与 AI 语义闭环（§14、§16）**：补齐 Tailwind CSS v4 `@custom-variant dark` + `@theme inline` 权威接入指南与 `python3 validate.py --brand <path>` 覆写校验流程；明确 AI 来源徽标与草稿容器的 `ai-subtle` / `ai-text` / `ai-border` 语义令牌消费规范。

## 16. AI Native 与生成式交互

### 16.1 透明标注与 AI 语义令牌 [细化]

AI 生成的摘要、译文、标签、报告段落或推荐结果 MUST 在结果旁标明来源，例如「AI 译文」。使用图标时提供可访问名称。混合内容标清生成范围；模型或生成时间影响判断时，在来源详情中显示可核实的信息。

**AI 来源徽标与草稿容器令牌契约：**

- **AI 来源徽标**：MUST 消费 **`ai-subtle`**（底色）+ **`ai-text`**（文字与图标前景色，已通过 WCAG ≥4.5:1 与 APCA ≥60 Lc）+ **`1px solid var(--color-ai-border)`**（结构装饰边界），尺寸遵守 §4 Badge 契约（`0.75rem / 1.3333`、`500`、高 `22px`、圆角 `6px`）。不得借用主操作 `primary` 或业务状态色（`success`/`info`/`warning`）混淆 AI 来源语义。
- **AI 草稿与待采用候选容器**：流式生成区、未采用的 AI 摘要/译文/建议草稿块及版本对比中的 AI 候选侧 SHOULD 使用 **`ai-subtle`** 底色与 **`1px solid var(--color-ai-border)`** 边界区分于人工正文；容器标头与来源提示使用 **`ai-text`**，草稿正文与次要信息分别使用 **`text`** 与 **`text-muted`**（两者在 `ai-subtle` 上均已满足 WCAG ≥4.5:1 且 APCA 分别 ≥75 / ≥60 Lc）。容器内的交互操作按钮仍按 §6 消费常规主/次/`ghost` 按钮令牌。当用户明确「采用」并合入正式内容后，移除 `ai-subtle` 草稿态，按常规 `surface` 正文呈现并保留来源记录与回退入口。

### 16.2 流式与异步生成

在目标区域（AI 草稿容器内）呈现可核实的当前阶段，例如「正在抽取正文…」「正在生成第 2 节…」。MUST 避免笼统的「处理中…」和虚构的百分比。生成期间用户可继续浏览、检索或编辑其他区域；返回后可找到进度与结果。读屏按阶段以 `aria-live="polite"` 温和播报，逐字流式更新保持安静，不抢焦点。

### 16.3 可控与可逆

进行中 MUST 提供「停止生成」，停止后保留输入与已有片段，并标明结果不完整。失败只重试受影响的步骤或段落，保留上下文和已完成内容。允许局部手改或重新生成；覆盖前展示新旧版本差异（候选侧保留 `ai-subtle` 区分），由用户选择采用或保留，采用后仍可回退。

### 16.4 高风险写操作前置确认

AI 要写入配置、删除对象或对外推送时，MUST 先展示具体对象、数量或接收方、拟写入内容、影响和可恢复性。只有用户确认当前预览后才执行；取消保留原状态，变更对象或内容须重新确认。完成反馈列出实际生效的范围，部分失败单独说明。

### 16.5 无 AI 时的替代路径

限额耗尽、服务不可用或用户关闭 AI 时，说明具体原因，提供实际可用的恢复或替代入口。浏览、检索、手动编辑和保存 MUST 继续可用，已有数据与草稿可达；只停用依赖生成服务的操作。
