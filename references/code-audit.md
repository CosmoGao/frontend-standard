# 业务源码静态审计

从 [Skill 入口](../SKILL.md) 进入 Implement 或 Design Review。对 React 组件、Tailwind 类、Radix 原语封装及通用 HTML/CSS，先按表定位候选，再追到实际消费样式、组件渲染结果与可访问性树。条款以[主规范](../FRONTEND-SPEC.md)为准。

| 规则 ID | 搜索模式与命中条件 | 条款 | 修复与复验 |
|---|---|---|---|
| `raw-hex-color` | 业务组件 HEX 颜色字面量，如 `color: #475569`、`text-[#475569]`。排除 `tokens.css` 与 `brand-overrides.css`。 | §3、§14 | 次要文字改用 `color: var(--color-text-muted)`，浅深各核对一次。 |
| `raw-color-function` | 业务样式中直接硬编码的 `rgb()` / `rgba()` / `hsl()` / `hsla()` / `oklch()` / `oklab()` 颜色字面量。排除 `tokens.css` / `brand-overrides.css` 及 `hsl(var(--…))`。 | §3、§14 | 改用对应浅深主题的语义颜色变量，浅深主题分别复验对比度。 |
| `tailwind-palette-color` | Tailwind 硬编码内置色板类，如 `bg-blue-600`、`text-slate-500`、`border-gray-200`、`dark:bg-slate-900`、`bg-white`、`text-black`（含透明度斜杠修饰）。 | §3、§14 | 改用 `@theme inline` 映射的语义类（如 `bg-surface`、`text-text-muted`、`border-control-border`）或 CSS 变量。 |
| `hsl-wrap-var` | `hsl(var(--…))` 包住完整 HEX 值或其别名；先追到定义，区分真正的 HSL 通道。 | §3、§14 | 消费完整颜色用 `var(--color-text)` 或已映射的 `var(--foreground)`。 |
| `outline-none-no-focus` | `outline: none`、`outline-style: none/hidden`、`focus:outline-none`、`outline-hidden`，在组件及其公共样式中均缺有效可见焦点补偿（如 `:focus-visible` 轮廓、正宽度 `focus-visible:outline-2` 或 `focus-visible:ring-2`）。 | §6、§13 | 用 `:focus-visible` 绘制 `var(--focus-width) solid var(--color-focus)` 轮廓（或正宽度 `focus-visible:outline-2`），留 `var(--focus-offset)` 间隙。Tab 切入并在强制配色下复验。 |
| `active-scale` | 按钮 `:active` 中的 `scale()`、独立 `scale` 属性或 `active:scale-95`。 | §4.2、§6 | 移除缩放，用对应按钮的 active 背景或边界。按住时位置、尺寸稳定。 |
| `placeholder-opacity` | `::placeholder` 设置小于 1 的 opacity、`placeholder:opacity-50`，或 Tailwind 透明度斜杠语法（如 `placeholder:text-muted-foreground/50`、`placeholder:text-[var(--color-text-placeholder)]/60`）。 | §3、§7 | 用不透明的 `var(--color-text-placeholder)` 与 `opacity: 1`，复验占位文字对实际背景的双指标比值。 |
| `control-uses-decorative-border` | input、checkbox、次按钮上使用 `var(--color-border)`、`var(--border)`、`border-[var(--border)]` 或映射到它的 `border-border`。 | §3.1、§6–7 | 必要轮廓用 `var(--color-control-border)`，hover/active 使用对应状态。装饰分割线仍用 `border`。 |
| `fixed-table-row-height` | 表格行或单元格内容容器死锁 `h-10` / `height: 40px`；用两行中文核实是否裁切。 | §8、§11 | 移除固定高度与裁切；用可增长的内层容器承载 `min-height: var(--table-row-h)`，列宽缩小时复验。 |
| `icon-button-no-label` | 仅图标的 `button`、`Button`、`IconButton`、Radix `*Trigger`（未带 `asChild`）或纯图标 `<a>`/`<Link>`（含 Lucide 等无 `Icon` 后缀的自闭合单图标子组件），缺少有效 `aria-label`、`aria-labelledby` 或读屏专用文字（如 `sr-only`）。 | §2.3、§6、§13 | 给按钮动作名称，如 `aria-label="关闭预览"`，装饰图标设为 `aria-hidden="true"`。检查最终 DOM 名称，尤其是 `asChild` 转发。 |
| `glassmorphism-backdrop` | 卡片、导航或浮层以 `backdrop-blur` / `backdrop-filter: blur(…)` 和透明面叠出玻璃效果。 | §2.3、§2.5、§4 | 内容表面使用 `var(--color-surface)`，层级用边界和留白表达；必要模态遮罩使用 `overlay`。 |

## 行内豁免与复核

行内豁免语法为 `frontend-standard-ignore: <rule> (<reason>)`。在命中行同行或紧邻上一行用源语言注释，只豁免这个规则。括号内必须写具体、可验证的理由，空理由无效。例：原生表格行的 CSS 高度可能只提供最小行高，须验证长内容确实撑开后才能记录例外。

```css
.data-row {
  height: 40px; /* frontend-standard-ignore: fixed-table-row-height (原生表格行在两行中文样本中自然增高至 60px) */
}
```

每条未豁免线索记录 `path:line`、规则 ID、条款、测量和修复。沿用项目公共组件时，先检查最终 DOM 是否继承了焦点样式或名称，再判定违规。

## 常见组合问题

- 搜索框出现双重外框时，核对外层搜索容器和内部 input。保留一个必要边界并让容器显示内部输入焦点，再用 Tab 验证焦点环和点击范围。
- 深色选中行须成对消费 selected-bg 与 selected-fg，检查内部文字和图标是否另行覆盖前景色。次按钮在深色表面用 control-border 标出轮廓，不能只检查标签对比度。
