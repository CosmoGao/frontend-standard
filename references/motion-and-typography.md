# 动效、中英文排版与用户偏好

从 [Skill 入口](../SKILL.md) 实施或核查过渡动效、排版微工艺及三种用户偏好时，依据[主规范](../FRONTEND-SPEC.md) §4、§6、§9、§12–13 直接消费以下工程样板并按计算样式复验。

## 1. 三档时长与三条缓动曲线分工

所有动效均须消费 `tokens.css` 共享令牌，仅作状态过渡与空间定位，不做炫技装饰动画。

| 令牌 | 值 | 适用范围 |
|---|---|---|
| `--duration-fast` | `120ms` | 按钮/表格行 hover、active、focus、Popover/Tooltip 微反馈 |
| `--duration-normal` | `180ms` | Dialog 显隐、折叠面板、Segmented 滑块平移、局部内容切换 |
| `--duration-slow` | `240ms` | `480px` 抽屉（Drawer）、窄屏导航抽屉与大型弹层位移 |
| `--ease-out` | `cubic-bezier(0.22, 1, 0.36, 1)` | 元素**进入与展开**（干脆起步、轻柔落位） |
| `--ease-in` | `cubic-bezier(0.4, 0, 1, 1)` | 元素**退出与收起**（利落退场） |
| `--ease-standard` | `cubic-bezier(0.2, 0, 0, 1)` | 视野内**状态与位置变换**（滑块、指示条、分栏缩放） |

### 可打断抽屉与 Radix Popover 锚点（Bad vs Good）

```css
/* Bad 1：按钮按下缩放，或把高频列表筛选做成逐行交错动画 */
.btn-bad:active { transform: scale(0.96); }
.list-row-bad { animation: row-in 240ms ease both; animation-delay: calc(var(--i) * 35ms); }

/* Bad 2：弹层写死 transform-origin: top center，翻转到触发器上方时反向错位 */
.popover-bad { transform-origin: top center; }

/* Good 1：右侧抽屉进入用 --ease-out、退出用 --ease-in，沿原路往返且中途按 Escape 立即反向 */
.drawer {
  transform: translateX(100%);
  transition: transform var(--duration-slow) var(--ease-in);
  will-change: transform;
}
.drawer[data-state="open"] {
  transform: translateX(0);
  transition: transform var(--duration-slow) var(--ease-out);
}

/* Good 2：Radix Popover / Dropdown 锚定触发边缘并随视口翻转自动更新原点 */
.popover-content {
  background: var(--color-surface-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-overlay);
  transform-origin: var(--radix-popover-content-transform-origin);
  transition:
    opacity var(--duration-fast) var(--ease-out),
    transform var(--duration-fast) var(--ease-out);
}
.popover-content[data-state="closed"] {
  opacity: 0;
  transform: scale(0.97);
  transition:
    opacity var(--duration-fast) var(--ease-in),
    transform var(--duration-fast) var(--ease-in);
}

/* Good 3：按钮仅用颜色/边界即时按下反馈，绝不 scale()；高频过滤列表零过渡延迟 */
.btn-secondary {
  transition:
    background-color var(--duration-fast) var(--ease-standard),
    border-color var(--duration-fast) var(--ease-standard);
}
.btn-secondary:hover { background: var(--color-surface-hover); border-color: var(--color-control-border-hover); }
.btn-secondary:active { background: var(--color-surface-active); border-color: var(--color-control-border-active); }
```

> 复验要求：① 抽屉展开到一半按 `Escape`，或在折叠面板收起途中再次点击，应从当前位置平滑反向且不锁键盘输入；② 连续勾选表格、键入 Command Palette 过滤词或按方向键切换列表项时，选中态与计数须零延迟跟随。

## 2. 4 项现代 CSS 排版微工艺与 Windows 微软雅黑回退（Bad vs Good）

### Bad（常见光学排版与跨平台失误）

```css
/* Bad 1：全局开 antialiased 导致浅底 14px 中文笔画发虚 */
* { -webkit-font-smoothing: antialiased; }

/* Bad 2：把英文负字距挂在整个标题容器上，中文标题挤成一团 */
h1, h2 { letter-spacing: -0.025em; }

/* Bad 3：锁定 px 根字号破坏浏览器字号缩放；用固定 px 行高导致放大重叠 */
html { font-size: 14px; }
body { font-size: 14px; line-height: 22px; }

/* Bad 4：Windows 微软雅黑无 500 字重，仅靠 400 vs 500 区分字段标签与值会完全塌平 */
.field-label-bad { font-weight: 500; color: var(--color-text); }
.field-value-bad { font-weight: 400; color: var(--color-text); }
```

### Good（2.0 光学排版、4 项现代微工艺与跨平台层级样板）

```css
/* 不锁定 html 根字号；消费 rem 字号与无单位行高，原生尊重用户浏览器缩放 */
body {
  background: var(--color-bg);
  color: var(--color-text);
  font-family: var(--font-sans);
  font-size: var(--font-size-body);      /* 0.875rem (16px 根下 = 14px) */
  line-height: var(--line-height-body);  /* 1.5714 (≈ 22px) */
  font-optical-sizing: auto;
  letter-spacing: 0;
  text-wrap: pretty;                     /* 微工艺 1：长段正文折行均衡 */
  text-autospace: normal;                /* 微工艺 4：中西文与数字自动留隙（禁止手敲硬空格） */
}

/* 微工艺 2：仅在深色模式下抗锯齿，防止暗底浅字发糊；浅色保留次像素清晰度 */
html[data-theme="dark"] {
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* 微工艺 1：标题折行均衡；中文标题严禁负字距 */
:is(h1, h2, h3, h4, .card-title, .empty-title) {
  font-weight: var(--font-weight-heading);
  letter-spacing: 0;
  text-wrap: balance;
}

/* 仅 ≥20px 的纯拉丁片段或大号 KPI 数字允许轻微负字距，窄屏回退为 0 */
.kpi-figure,
.latin-display-segment {
  font-size: var(--font-size-title-lg);
  letter-spacing: -0.015em;
}
@media (max-width: 767px) {
  body { font-size: var(--font-size-mobile); line-height: var(--line-height-mobile); }
  .kpi-figure, .latin-display-segment { letter-spacing: 0; }
}

/* 微工艺 3：数值列、KPI、时间戳、版本号、IP 与编号启用等宽数字与斜杠零 */
.numeric-cell,
.kpi-figure,
.code-id {
  font-variant-numeric: tabular-nums slashed-zero;
}
.code-id { font-family: var(--font-mono); }

/* Windows 微软雅黑无 500 字重回退策略：组合 text-muted 色阶 + 4px 间距 + 600 分组标题 */
.field-group-title { font-size: var(--font-size-title-sm); font-weight: var(--font-weight-heading); color: var(--color-text); }
.field-label { display: block; margin-bottom: var(--space-1); font-weight: var(--font-weight-label); color: var(--color-text-muted); }
.field-value { font-weight: var(--font-weight-body); color: var(--color-text); }

/* 选区高亮与内部滚动条细节（绝不隐藏仍有溢出的滚动条） */
::selection {
  background: var(--color-selected-bg);
  color: var(--color-text);
}
.main-scroll,
.sidebar-nav,
.table-scroll,
pre {
  scrollbar-color: var(--color-control-border) transparent;
  scrollbar-width: thin;
}
```

## 3. 三种用户偏好完整 CSS 样板与叠加验收

引入同版本 `tokens.css` 后，变量层已自动承载 `prefers-reduced-motion: reduce`（三档时长归零）与 `prefers-contrast: more`（`focus-width: 3px` 及浅/深三态 `control-border*` 严格递增）。组件层须补齐静止骨架屏与 `forced-colors` 实体轮廓：

```css
/* 组件基础消费 */
.control,
.btn-secondary {
  border: var(--border-width) solid var(--color-control-border);
}
:focus-visible {
  outline: var(--focus-width) solid var(--color-focus);
  outline-offset: var(--focus-offset);
}

/* 1) 减少动效：tokens.css 已将 --duration-fast/normal/slow 同步归为 0ms；组件同步关闭扫光 */
@media (prefers-reduced-motion: reduce) {
  .drawer,
  .popover-content,
  .segmented-thumb {
    transition: none;
    animation: none;
  }
  .skeleton {
    animation: none;
    background: var(--color-skeleton-bg);
  }
}

/* 2) 强制配色：仅靠阴影（shadow-sm / shadow-overlay）或底色差的控件必须补实体边框与系统焦点 */
@media (forced-colors: active) {
  .control,
  .btn-secondary,
  .btn-primary,
  .btn-danger,
  .segmented-thumb,
  .dialog-surface {
    border: 1px solid ButtonText;
  }
  :focus-visible {
    outline: var(--focus-width) solid Highlight;
    outline-offset: var(--focus-offset);
  }
}
```

仅持有单文件主规范、未导入 `tokens.css` 时，将以下 2.0 官方真源覆写放在基础主题变量之后：

```css
@media (prefers-reduced-motion: reduce) {
  :root {
    --duration-fast: 0ms;
    --duration-normal: 0ms;
    --duration-slow: 0ms;
  }
}
@media (prefers-contrast: more) {
  :root { --focus-width: 3px; }
  :root, :root[data-theme="light"] {
    --color-control-border: #475569;
    --color-control-border-hover: #334155;
    --color-control-border-active: #0F172A;
  }
  :root[data-theme="dark"] {
    --color-control-border: #94A3B8;
    --color-control-border-hover: #CBD5E1;
    --color-control-border-active: #F1F5F9;
  }
}
```

### 叠加验收清单

1. **单独与叠加实测**：在浅/深主题下分别开启并**同时叠加** `prefers-reduced-motion: reduce` + `prefers-contrast: more` + `forced-colors: active`。
2. **三态单调递增**：开启 `prefers-contrast: more` 后，悬停与按下 `control-border` 不得退化变淡（全部 6 级中性表面 ≥4.5:1 且 `active > hover > default`），焦点环宽 `3px`、间隙 `2px`。
3. **零时长逻辑完整**：减少动效下，抽屉打开/关闭、Tab 切换、弹层关闭回焦与 Skeleton 静态加载文字仍全部正常触发。
4. **200% 缩放复验**：检查桌面 `14/22px`、窄屏 `16/24px` 下的中英文换行、数字纵向对齐与控件高度无裁切。
