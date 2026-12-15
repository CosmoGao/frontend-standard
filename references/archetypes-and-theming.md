# 场景预设、Tailwind CSS v4 与主题工程

从 [Skill 入口](../SKILL.md) 规划产品模态、阅读容器、Tailwind v4 接线、品牌覆写或深色质感细节时，对照[主规范](../FRONTEND-SPEC.md) §1.1、§3、§4、§6、§9–10 与 §14 落地以下工程样板。

## 1. 三种官方场景预设决策对照

开工前 MUST 按路由显式声明场景预设（未声明默认 `Console / Workbench`）；所有预设共享第 1.1 节不可妥协内核，不得在任何预设下削弱 WCAG+APCA 双门禁、固定壳或粗指针 `≥44px` 触控目标。

| 决策维度 | `Console / Workbench`（默认） | `Editorial / Reading` | `Dense Data / Canvas` |
|---|---|---|---|
| 典型路由 | 后台列表、详情、表单、总览、设置 | 长文文档、知识库、情报研报、Master-Detail 批注 | 高密数据表、日志/指标检视、节点拓扑画布、监控多栏 |
| 正文与阅读行宽 | 桌面 `0.875rem / 1.5714`（14/22px），窄屏 `1rem / 1.5`；表单 `≤800px` | 外围壳沿用基线；阅读正文 `.prose` 用 `0.9375rem–1rem / 1.75`（15–16px / 1.75）与 **`max-width: 65ch`** | 核心主值不压到 `12px`；全局数值启用 `tabular-nums slashed-zero` |
| 控件与行高密度 | 默认控件 `36px`、紧凑 `32px`；表格行 `min-height: 40px` | 外围壳 `36px / 32px`；侧栏列表强调静默默认态与多层级选中 | 工具栏默认可用 `32px`（粗指针主要操作仍 `≥44px`）；显式高密表行 `≥36px` 且多行自然撑开 |
| 优先组合模板 | `§10.1–10.5`、`§10.7–10.10` | `§10.6`、`§10.10`、`§10.5`、`§10.9` | `§10.1`、`§10.4–10.6`、`§10.9–10.10` |

### `.prose` 长文阅读容器完整 CSS 样板（`Editorial / Reading`）

```css
/* 仅作用于阅读正文容器，不覆写外围应用壳字号 */
.prose {
  max-width: 65ch; /* 约 35–42 汉字/行，取代过宽的 800px 阅读行宽 */
  font-size: 0.9375rem; /* 15px；长篇深度阅读可取 1rem (16px) */
  line-height: 1.75;
  color: var(--color-text);
  font-optical-sizing: auto;
  text-wrap: pretty;
  text-autospace: normal;
}

.prose :is(h1, h2, h3, h4) {
  color: var(--color-text);
  font-weight: var(--font-weight-heading);
  letter-spacing: 0; /* 中文标题严禁负字距；若采用经批准衬线体可在此声明 font-family */
  text-wrap: balance;
  scroll-margin-top: calc(var(--header-h) + var(--space-4));
}
.prose h1 { font-size: var(--font-size-title-lg); line-height: var(--line-height-title-lg); margin: 0 0 var(--space-4); }
.prose h2 { font-size: var(--font-size-title-md); line-height: var(--line-height-title-md); margin: var(--space-6) 0 var(--space-3); }
.prose h3 { font-size: var(--font-size-title-sm); line-height: var(--line-height-title-sm); margin: var(--space-5) 0 var(--space-2); }
.prose h4 { font-size: var(--font-size-body); line-height: var(--line-height-body); margin: var(--space-4) 0 var(--space-2); }

.prose p + p { margin-top: var(--space-4); }

.prose blockquote {
  margin: var(--space-4) 0;
  padding: var(--space-3) var(--space-4);
  background: var(--color-surface-subtle);
  border-inline-start: 3px solid var(--color-focus);
  border-radius: 0 var(--radius-control) var(--radius-control) 0;
  color: var(--color-text-muted);
}

.prose :not(pre) > code {
  font-family: var(--font-mono);
  font-size: 0.875em;
  background: var(--color-code-bg);
  border: 1px solid var(--color-code-border);
  border-radius: 4px;
  padding: 0.125em 0.375em;
  color: var(--color-text);
}

.prose pre {
  margin: var(--space-4) 0;
  padding: var(--space-4);
  overflow-x: auto; /* 仅代码块内部横滚 */
  background: var(--color-code-bg);
  border: 1px solid var(--color-code-border);
  border-radius: var(--radius-control);
  font-family: var(--font-mono);
  font-size: var(--font-size-body);
  line-height: 1.6;
}

.prose a.citation {
  font-size: var(--font-size-small);
  font-variant-numeric: tabular-nums;
  vertical-align: super;
  line-height: 1;
  padding: 0 2px;
  color: var(--color-link);
  text-decoration: underline;
  text-underline-offset: 2px;
}
.prose a.citation:focus-visible {
  outline: var(--focus-width) solid var(--color-focus);
  outline-offset: var(--focus-offset);
  border-radius: 3px;
}
```

## 2. Tailwind CSS v4 权威接入与 Bad vs Good 对照

Tailwind v4 默认用 `@media (prefers-color-scheme: dark)` 驱动 `dark:`，且不带 `inline` 的 `@theme` 会生成 `:root` 静态声明导致自引用循环。必须同时使用 **`@custom-variant dark`** 与 **`@theme inline`**。

### Bad（会导致主题失步或变量自引用失效）

```css
/* Bad 1：未重写 dark 变体，系统为深色而用户手选浅色时 dark:* 错误生效 */
@import "tailwindcss";
@import "./docs/frontend-standard/tokens.css";

/* Bad 2：省略 inline 导致 --color-surface: var(--color-surface) 自引用循环 */
@theme {
  --color-surface: var(--color-surface);
}

/* Bad 3：旧 shadcn 模板把完整 HEX 包进 hsl()，颜色解析为无效值 */
:root { --foreground: var(--color-text); }
.title { color: hsl(var(--foreground)); }
```

### Good（可复制的完整 Tailwind CSS v4 入口样式）

```css
@import "tailwindcss";
@import "./docs/frontend-standard/tokens.css";
/* 可选：经 python3 validate.py --brand 校验通过的品牌覆写，必须放在 tokens.css 之后 */
/* @import "./brand-overrides.css"; */

/* 将 dark: 变体唯一绑定到 html[data-theme="dark"]，杜绝与系统偏好分叉 */
@custom-variant dark (&:where([data-theme="dark"], [data-theme="dark"] *));

/* 必须保留 inline：工具类直接输出 var(--color-*)，切主题时零重编译实时响应 */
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

  /* 主操作、选中、焦点、链接、必要轮廓与遮罩 */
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

  /* 状态语义（含独立错误边界 danger-border） */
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

渲染前尽早写入唯一主题真源（防首屏闪烁，持久化失败不阻断页面）：

```html
<script>
  (() => {
    let theme = null;
    try { theme = localStorage.getItem('app-theme'); } catch {}
    if (theme !== 'light' && theme !== 'dark') {
      theme = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    }
    document.documentElement.dataset.theme = theme;
  })();
</script>
```

## 3. 品牌覆写（`brand-overrides.css`）与 `--brand` 校验范式

仅在获批后覆写主色、选中或链接等品牌色，严禁在单页或组件内零散换色。所有覆写颜色须为完整 6 位 `#RRGGBB`（仅 `overlay` 允许 8 位 `#RRGGBBAA`），浅/深及 hover/active 必须成组补齐。

### Bad（只改浅色主色，深色失配且未跑 `--brand`）

```css
/* Bad：漏配深色与 hover/active，且使用 rgb() 字面量无法被 --brand 接受 */
:root {
  --color-primary: rgb(29, 78, 216);
}
```

### Good（集中成组覆写 + 官方双指标实算）

```css
/* src/styles/brand-overrides.css（在 tokens.css 之后引入） */
:root,
html[data-theme="light"] {
  --color-primary: #1D4ED8;
  --color-primary-hover: #1E40AF;
  --color-primary-active: #1E3A8A;
  --color-link: #1D4ED8;
  --color-link-hover: #1E40AF;
  --color-link-active: #1E3A8A;
}

html[data-theme="dark"] {
  --color-primary: #2968EE;
  --color-primary-hover: #2F6DF1;
  --color-primary-active: #2C6BEF;
  --color-link: #93C5FD;
  --color-link-hover: #B4D7FE;
  --color-link-active: #D4E8FF;
}
```

同步将同一组覆写及批准文号记录到 `project-brand.json` 后，在业务项目根目录运行只读校验（自动与基线 `tokens.json` 合并并实算全部 382 组 WCAG 2.x + W3 APCA 组合与高对比单调性）：

```bash
python3 docs/frontend-standard/validate.py --brand src/styles/brand-overrides.css
python3 docs/frontend-standard/validate.py --brand project-brand.json --json
```

- 退出码 `0`：382 组双指标与高对比单调性全部通过，可合入；
- 退出码 `1`：存在 WCAG、APCA、深色实心对 `surface-elevated` <3:1、高对比退化或 HEX 格式失败，按输出列表修正后重跑；
- 退出码 `2`：文件路径错误或 CSS/JSON 语法错误。

## 4. 两类选中态：单行导航 vs 多层级列表/卡片

### Bad（把多层级卡片整块刷成单色 `selected-fg`，压扁信息层级）

```tsx
/* Bad：摘要、时间戳与状态徽标全部继承 text-selected-fg，深色/浅色下失去主次 */
<li className="bg-selected-bg text-selected-fg p-3">
  <h3>季度预算复核</h3>
  <p>包含 3 条待确认差额项 · 14:20</p>
  <span className="border border-current px-1.5">待处理</span>
</li>
```

### Good（单行导航用成对前景；多层级列表/卡片保留四层层级 + 左侧 3px 指示条）

```tsx
/* Good A：单行导航项（侧栏 / 单行 Tab）—— selected-bg + selected-fg + 字重 + aria-current */
<a
  href="/reports"
  aria-current={isActive ? 'page' : undefined}
  className={cn(
    'flex h-9 items-center gap-2 rounded-[var(--radius-control)] px-3 text-sm',
    isActive
      ? 'bg-selected-bg text-selected-fg font-medium'
      : 'text-text hover:bg-surface-hover active:bg-surface-active',
  )}
>
  <FileText className="size-5 shrink-0" aria-hidden="true" />
  <span>研报队列</span>
</a>

/* Good B：多层级列表/卡片（Master-Detail / 复杂表格行）—— 完整四层独立色阶 + 左侧 3px focus 指示条
 * 行容器 <li> 承担底部分隔线与选中背景；主选择 <button> 仅包含 phrasing content（<span>/<time>），
 * 第 4 层行内动作按钮置于同级，避免非法 <button> 嵌套 <button> 或 <div>/<p>。
 */
<li
  className={cn(
    'flex items-start gap-2 border-b border-border border-s-[3px] px-3 py-2.5 transition-colors',
    isSelected
      ? 'bg-selected-bg border-s-focus'
      : 'bg-surface border-s-transparent hover:bg-surface-hover active:bg-surface-active',
  )}
>
  <button
    type="button"
    aria-current={isSelected ? 'true' : undefined}
    className="min-w-0 flex-1 text-start focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
  >
    <span className="flex items-center justify-between gap-2">
      {/* 第 1 层：主标题保持 text */}
      <span className="font-medium text-text truncate">季度预算复核</span>
      {/* 第 3 层：状态徽标保持独立状态令牌，不被选中态染蓝 */}
      <span className="inline-flex h-[22px] shrink-0 items-center rounded-[var(--radius-badge)] bg-warning-subtle px-2 text-xs font-medium text-warning-on-subtle">
        待处理
      </span>
    </span>
    {/* 第 2 层：次要摘要与时间戳保持 text-muted */}
    <span className="mt-1 block text-sm text-text-muted line-clamp-2">
      包含 3 条待确认差额项 · <time className="tabular-nums">14:20</time>
    </span>
  </button>

  {/* 第 4 层：同级行内动作按钮（静默无框 ghost + 可访问名称；粗指针/触控环境扩展至 ≥44×44px） */}
  <button
    type="button"
    aria-label="更多操作：季度预算复核"
    className="inline-flex size-8 shrink-0 items-center justify-center rounded-[var(--radius-control)] border-0 bg-transparent text-text-muted hover:bg-surface-hover hover:text-text active:bg-surface-active focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
  >
    <MoreHorizontal className="size-4" aria-hidden="true" />
  </button>
</li>
```

## 5. 深色弹层景深与无灰边实心主/危按钮

2.0 已确保浅/深实心主按钮（`#2563EB` / `#2866EC`）与危险按钮（`#C81E1E` / `#D23136`）对全部容器表面（含 `surface` 与 `surface-elevated`）直接满足非文本 ≥3.0:1，且统一纯白文字 `#FFFFFF`、深色悬停提亮。

### Bad（深色弹层与底面同色发平；给实心按钮套银灰外框补丁）

```css
/* Bad 1：弹层复用 surface 且缺少 shadow-overlay，深色下与下方卡片粘连 */
.dialog-bad { background: var(--color-surface); border: 1px solid var(--color-border); }

/* Bad 2：沿用 1.0 灰边补丁，按钮边缘发灰生硬 */
.btn-primary-bad {
  background: var(--color-primary);
  color: var(--color-primary-fg);
  border: 1px solid var(--color-control-border);
}
```

### Good（`surface-elevated` + `shadow-overlay` 景深分离；无灰边实心按钮配顶部 1px 微高光）

```css
/* Good 1：Dialog / Drawer / Popover / Command Palette 消费抬升面与分主题阴影 */
.dialog-surface {
  background: var(--color-surface-elevated);
  color: var(--color-text);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-overlay);
}

/* Good 2：浅深实心主/危按钮均无灰边；深色可选顶部 1px 微亮内高光增强立体感 */
.btn-primary {
  min-height: var(--control-h);
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-control);
  background: var(--color-primary);
  color: var(--color-primary-fg);
  font-weight: var(--font-weight-label);
  transition: background-color var(--duration-fast) var(--ease-standard);
}
.btn-primary:hover { background: var(--color-primary-hover); }
.btn-primary:active { background: var(--color-primary-active); }

.btn-danger {
  min-height: var(--control-h);
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-control);
  background: var(--color-danger);
  color: var(--color-danger-fg);
  font-weight: var(--font-weight-label);
  transition: background-color var(--duration-fast) var(--ease-standard);
}
.btn-danger:hover { background: var(--color-danger-hover); }
.btn-danger:active { background: var(--color-danger-active); }

/* 可选：在 brand-overrides.css 中定义深色实心按钮顶部 1px 微亮内高光变量，业务样式直接消费变量以保持 --audit-src 零命中：
 * html[data-theme="dark"] { --shadow-solid-highlight: inset 0 1px 0 #FFFFFF24; }
 */
html[data-theme="dark"] :is(.btn-primary, .btn-danger) {
  box-shadow: var(--shadow-solid-highlight, none);
}

@media (forced-colors: active) {
  .dialog-surface,
  .btn-primary,
  .btn-danger { border: 1px solid ButtonText; }
}
```
