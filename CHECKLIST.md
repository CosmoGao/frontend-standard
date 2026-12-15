# 实施与验收清单 · v2.0

日期：2026-12-15（Asia/Shanghai，UTC+8）。开发 AI 必须记录证据；未执行不得打勾。每项可标记“通过 / 不通过 / 未验证 / 不适用（理由）”。

## 开工前

- [ ] 完整读取主规范（`FRONTEND-SPEC.md` v2.0）和当前项目规则，列出优先级与冲突。
- [ ] 明确声明本次采用的产品场景预设（`Console / Workbench` 默认、`Editorial / Reading` 或 `Dense Data / Canvas`）及对应密度、阅读行宽与高密行高边界；确认不可妥协内核全部保留。
- [ ] 确认是否需要品牌主题覆写：若需覆写颜色，规划 `brand-overrides.css` / `project-brand.json` 并纳入 `python3 validate.py --brand <path>` 校验；保留现有产品名/logo，缺失资产只用文字，品牌覆盖有批准和版本。
- [ ] 确认本次授权路由、组件、模板（`10.1`–`10.10`）与业务字段，不直接复制规范示例的业务结构。
- [ ] 找到已有组件与主题入口，列复用映射；不为换肤迁移框架。
- [ ] 规划同名浅深 token、按钮状态、内容状态和键盘路径。

## 令牌与视觉

- [ ] `python3 validate.py`（业务副本用 `--vendor --no-write`）通过，JSON / CSS / 主规范表格及 `media` 偏好真源一致，382 组 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标全部通过；项目品牌覆写经 `python3 validate.py --brand <path>` 全绿实算。
- [ ] 组件引用语义变量，无散落 HEX、硬编码 `rgb()/oklch()`、Tailwind 色板类或随意 `color-mix`；完整颜色不套 `hsl()`。
- [ ] 字号与行高消费 `rem` 与无单位数值，不锁定用户根字号；默认 `Console` 桌面计算样式 14/22px、窄屏 16/24px；`Editorial` 阅读容器 `.prose` 为 15–16px / 行高 1.75 / `max-width: 65ch`。
- [ ] 标题 16/20/24 层级清楚，正文、核心字段主值与按钮标签未缩到 12px；用户缩放 200% 不截字。
- [ ] Badge / Tag 遵循 12/16px、`500`、高 22px、圆角 6px 契约，单张卡片或单行列表 ≤3 个微标签（超出折叠），且不充当小触控按钮。
- [ ] 遵守边框预算与静默默认态：优先通过留白与 `bg` / `surface` / `surface-subtle` 面差建立层级，无卡片内嵌套带框卡片（套娃盒）；`ghost` 与文字按钮默认无框且悬停/按下无实线边框。
- [ ] 默认间距 4/8 序列；控件圆角 8px、卡片与弹层 12px、卡片默认扁平（`shadow-card: none`）；非默认胶囊或厚重阴影。
- [ ] 必要控件边界使用 `control-border`；`border` / `code-border` / `ai-border` 仅作结构装饰边线；浅深实心主按钮与危险按钮均不套 `control-border` 灰边补丁。
- [ ] 主操作、状态色、AI 语义色（`ai-*`）与图表色语义独立；状态有文字，图表有标签/纹理/线型。

## 控件状态（浅/深分别核对）

- [ ] 主/次/`ghost`/文字/危险按钮都有 default、hover、active、focus-visible、disabled、loading；浅深实心主/危按钮统一纯白字且深色悬停朝提亮方向演进，无灰边补丁；`ghost` 悬停无实线边框。
- [ ] 输入有 default、hover、focus、invalid、readonly、disabled；错误输入框边界使用独立 `danger-border`，独立错误说明与状态文字使用 `*-text`（不混用 `danger-text` 作错框）。
- [ ] 占位文字使用独立不透明 `text-placeholder`（`opacity: 1`），不混用 `text-muted` 或叠加额外透明度，与已填值清晰分层。
- [ ] 选中态按层级区分：单行导航使用 `selected-bg` + `selected-fg`；多层级列表/卡片/表格行选中采用低饱和 `selected-bg` + 起始侧 `2–3px` `focus` 指示条，保留内部 `text` / `text-muted` / 独立状态徽标完整四层信息层级，未强制整卡刷成单色 `selected-fg`。
- [ ] 弹层与浮层景深分离：Dialog / Drawer / Popover / Command Palette 消费 `surface-elevated` + `shadow-overlay`（深色与下方 `surface` 分层清晰）；Segmented 滑块等轻抬升使用 `shadow-sm`。
- [ ] 常规桌面按钮/输入 `min-height: 36px`，紧凑 `32px`（`Dense Canvas` 工具栏可用 `32px`）；没有无依据放大整页按钮。
- [ ] 触控主要操作可点击区域 ≥44×44px；`pointer: coarse` 常用目标合理扩展（高密预设亦不得削弱）。
- [ ] 图标按钮有可访问名称；tooltip 不是唯一说明；hover 操作也可键盘访问。
- [ ] `loading` 不抖宽、不重复提交；禁用状态确实阻止所有激活路径。

## 排版、动效与用户偏好

- [ ] 启用 `font-optical-sizing: auto`；中文正文与标题计算字距为 `0`。负字距仅用于 ≥20px 的拉丁字母或核心指标数字，核对混排与窄屏归 `0`。
- [ ] 落实 4 项现代 CSS 排版微工艺：标题 `text-wrap: balance` / 正文 `text-wrap: pretty`；仅 `html[data-theme="dark"]` 启用 `-webkit-font-smoothing: antialiased`（浅色不滥用）；数值/指标/编号启用 `font-variant-numeric: tabular-nums slashed-zero`；正文声明 `text-autospace: normal`；`::selection` 与 `scrollbar-color` 清晰可读。
- [ ] 核查 Windows 微软雅黑无 `500` 字重回退场景：未仅靠 `400` vs `500` 区分标签与正文，已具备可变字体或通过 `text-muted` 色阶 + 间距 + `600` 分组标题维持清晰层级。
- [ ] 动效遵循三档时长与缓动曲线分工：`--duration-fast`（120ms）/ `--duration-normal`（180ms）/ `--duration-slow`（240ms，用于抽屉与大型弹层），配合 `--ease-out`（进入）/ `--ease-in`（退出）/ `--ease-standard`（视野内变换）。
- [ ] 按住按钮即有清晰颜色或边界反馈，位置和尺寸稳定，无 `scale()`。快捷键切换、表格多选、列表筛选与 Command Palette 实时过滤均即时响应，无逐行/逐项等待动画。
- [ ] 抽屉、弹层、折叠面板过渡途中点击切换可从当前位置反向，打开途中按 `Escape` 可立即关闭，键盘输入与回焦有效；进出沿同一路径，Popover/Dropdown/Menu 的 `transform-origin` 贴近触发边缘且翻转后同步更新。
- [ ] 浅深主题分别开启 `prefers-contrast: more`，`control-border` / `hover` / `active` 三态在全部中性表面均 ≥4.5:1 且严格单调递增（无 hover 退化、零色相漂移），焦点环 3px、间隙 2px。叠加 `prefers-reduced-motion: reduce`（三个时长令牌同步归零，Skeleton 静态呈现）与 `forced-colors: active` 时文字进度、系统轮廓均可见。

## 布局与滚动断言

- [ ] 长列表滚到底，侧栏品牌/顶栏的视口位置不变，`body` 没有第二个页面纵向滚动条。
- [ ] 主内容为页面滚动主体；长导航只在自身导航区滚动；Master-Detail 分栏各自独立滚动并在窄屏正常回退单列。
- [ ] 只有一个当前位置表达；侧栏当前项 + 页标题可共存，无同级重复面包屑。
- [ ] 一个页级主要操作组、组内最多一个主按钮；表单页头不重复底栏提交。
- [ ] 表单滚到最后字段，字段/错误/焦点不被底栏覆盖；底栏不跨侧栏。
- [ ] 200% 缩放、软键盘、窄屏操作条换行后，保存与取消均可达。
- [ ] 表格单行 `min-height` 标准 40px（`Dense Canvas` 显式高密模式不低于 36px），多行内容自然增高；冻结表头不遮页头。
- [ ] 表格与代码块仅局部横滚，应用整体不横滚；卡片和字段没有无提示裁切。

## 页面模板与高频组件（按所涉范围核对）

- [ ] 列表：搜索筛选、重置、排序、分页、多层级选中与批量范围语义正确。
- [ ] 详情：分组字段清楚、空值「—」与零值「0」区分、长编号可读/可复制。
- [ ] 表单：`label` 真实关联、必填说明、帮助/错误 `id`、`aria-invalid`/`aria-describedby`、`danger-border` 错框 + `danger-text` 说明、提交失败保留输入。
- [ ] 总览：少量中性指标（`tabular-nums slashed-zero`）与待办，时间口径真实，无填充式彩色 KPI。
- [ ] Tabs / Segmented Control（如适用）：方向键与 `aria-selected`/`aria-checked` 语义完整；Segmented 滑块消费 `surface-subtle` 轨道与 `shadow-sm`。
- [ ] Master-Detail / Settings / Auth（如适用）：分栏阅读 `.prose` 守住 `65ch` 行宽与多层级选中；设置页即时生效与批量保存语义分明；登录页干净居中无装饰渐变且键盘与 `autocomplete` 完整。
- [ ] Command Palette (⌘K)（如适用）：`role="dialog"` 模态焦点锁、实时过滤无逐行动画、方向键/`Enter`/`Escape` 与关闭回焦正确。
- [ ] 代码块与形态化 Skeleton（如适用）：代码块消费 `code-bg`/`code-border` 且复制反馈闭环；Skeleton 贴合真实内容几何、消费 `skeleton-bg`/`skeleton-highlight` 并在减少动效下静态呈现。
- [ ] 覆盖首次空、筛选空、首次加载、后台刷新、读取失败、权限不足、局部失败；离线按实际支持范围测。
- [ ] 0/1/大量行、长中文、长产品名、无空格编号、缺值均不破坏布局。

## 键盘与无障碍

- [ ] 全程仅键盘完成导航、筛选、打开详情、提交/纠错、菜单、Tabs/⌘K 与关闭弹层。
- [ ] Tab 顺序合理，无正 `tabindex`；跳到主内容链接可用；唯一 `<h1>`，地标和标题层级清楚。
- [ ] 用键盘检查 `:focus-visible`。默认焦点环宽 2px，开启 `prefers-contrast: more` 时宽 3px。两种模式均留 2px 间隙，轮廓完整可见，不被 `overflow` 裁切或 sticky 元素遮挡。
- [ ] 弹层有标题/描述，锁焦点、背景 `inert`、`Escape` 与关闭回焦正确。
- [ ] 满足 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标：正文 WCAG ≥4.5:1 且 APCA `|Lc| ≥ 75`；次要/链接/按钮/状态标签 WCAG ≥4.5:1 且 APCA `|Lc| ≥ 60`；占位文字 WCAG ≥4.5:1 且 APCA `|Lc| ≥ 45`；必要边界/图标/焦点/实心按钮对容器表面 WCAG ≥3.0:1；高对比轮廓 ≥4.5:1；项目覆写经 `--brand` 实算。
- [ ] 禁用和结构装饰边线例外没有被滥用；颜色不是唯一信号；`forced-colors` 仍有系统可见轮廓。
- [ ] 读屏检查字段名、当前导航、排序、选中、错误关联和反馈播报；toast 不淹没读屏。
- [ ] `prefers-reduced-motion: reduce` 下无非必要移动/闪烁，仍有清晰进度说明。

## 工程接入

- [ ] 唯一主题状态驱动 `html[data-theme="light"|"dark"]`，渲染前尽早设置防闪烁，持久化失败不破坏页面；未并存分叉的 `.dark` 真源。
- [ ] 使用 Tailwind CSS v4 时，已声明 `@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));` 并通过 `@theme inline` 映射 `tokens.css` 语义令牌；旧版 v3/shadcn 模板已移除对完整 HEX 的 `hsl()` 包装。
- [ ] 导入 `tokens.css` 后，各业务组件均已实际绑定字号、间距、边界、状态与触控目标，未把仅导入变量宣称为已完成。

## 文案与工艺

- [ ] 抄录同一流程的入口、进行中、完成反馈与结果状态，逐项对照动词和实际生效范围。
- [ ] 低、中风险可逆操作完成后可用键盘撤销，原对象与位置恢复；不可逆或高影响破坏性操作在确认前列出对象、范围与后果。
- [ ] 逐项裁减无语义渐变大数字、无序装饰编号、玻璃拟态和无统计口径的彩色 KPI；主操作、真实指标及步骤顺序仍可识别。

## AI Native 与生成式交互

- [ ] 在摘要、译文、标签、报告段落及推荐结果旁可辨 AI 来源；**AI 来源徽标消费 `ai-subtle` + `ai-text` + `ai-border`，AI 草稿容器消费 `ai-subtle` + `ai-border` 且正文保持 `text`/`text-muted`**；混合文稿标明生成范围，必要时可查模型或时间。
- [ ] 流式或后台生成有真实的阶段动词，读屏以 `aria-live="polite"` 按阶段播报；切换区域仍能浏览、检索和操作，返回后可找到任务。
- [ ] 运行中可停止，停止后保留输入和片段；模拟局部失败只重试失败段，核对相邻内容与手动编辑仍在。
- [ ] 局部手改或重新生成后可先比较版本、选择采用，再回退到原稿。
- [ ] 写配置、删除、对外推送前可核对对象、影响和预览；取消后核实零写入，更改内容后须重新确认。
- [ ] 分别在限额耗尽、服务不可用、主动关闭 AI 时验证原因与替代入口，完成一次浏览、检索、手动编辑和保存。

## 源码静态审计

- [ ] 按[源码核查表](references/code-audit.md)的全部规则 ID 检索业务代码（配合 `python3 docs/frontend-standard/validate.py --audit-src <dir>`），逐项复核计算样式、名称或交互，记录条款、`path:line` 与处置。行内豁免有匹配的规则及具体理由。

## 响应式与截图对照

每次记录：路由、所选场景预设、数据集、视口 CSS px、缩放、主题、输入设备、内容状态、截图路径。

| 主题 | 视口 | 缩放 | 路由/状态 | 结果/证据 |
|---|---|---|---|---|
| 浅色/深色 | 1440×900 | 100% | 所涉模板 + 内容状态 | 待项目填写 |
| 浅色/深色 | 1024×768 | 100% | 导航、分栏与工具栏 | 待项目填写 |
| 浅色/深色 | 768×1024 | 100% | 折叠断点/长表单 | 待项目填写 |
| 浅色/深色 | 390×844 | 100% | 单列/触控/软键盘 | 待项目填写 |
| 浅色/深色 | 320 CSS px 宽 | 100% | 重排与局部横滚 | 待项目填写 |
| 浅色/深色 | 桌面/有效 320px | 200% 及 400% | 放大与重排 | 待项目填写 |

- [ ] 相同路由/数据/视口的浅深截图对齐比较，没有暗色漏白、文字消失和错误背景。
- [ ] 宽窄截图显示按钮、控件密度、边框预算、导航与底栏真实边界，而非只截首屏。
- [ ] 交付列文件/路由/场景预设/偏离/未验证项；不把 382 个 token 组合通过描述为整站认证。
