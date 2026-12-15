# 业务源码静态审计

从 [Skill 入口](../SKILL.md) 进入 Implement 或 Design Review 时，先在业务项目根目录运行 `python3 docs/frontend-standard/validate.py --audit-src <src-dir>`（需要机器可读输出加 `--json`），再对照下表全部 **11 条规则 ID** 追到最终消费样式、组件渲染 DOM 与可访问性树。条款以[主规范](../FRONTEND-SPEC.md)为准。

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

## 11 条规则 Bad vs Good 正反代码对照

### 1. `raw-hex-color` — 禁止散落 HEX 颜色字面量

```tsx
/* Bad：硬编码 HEX，深色主题失配且脱离双指标校验 */
<p className="text-[#475569]">上次同步于 10 分钟前</p>

/* Good：消费语义颜色类或 CSS 变量 */
<p className="text-text-muted">上次同步于 10 分钟前</p>
```

### 2. `raw-color-function` — 禁止硬编码 `rgb()` / `hsl()` / `oklch()` 函数

```css
/* Bad：业务样式直接写死颜色函数，深浅主题无法联动 */
.card-alert {
  border-color: oklch(0.62 0.21 259);
  background: rgba(15, 23, 42, 0.06);
}

/* Good：消费 2.0 语义变量（令牌定义仅留在 tokens.css / brand-overrides.css） */
.card-alert {
  border-color: var(--color-danger-border);
  background: var(--color-surface-subtle);
}
```

### 3. `tailwind-palette-color` — 禁止 Tailwind 硬编码内置色板类

```tsx
/* Bad：硬编码内置色板，暗色需要满屏手写 dark:* 且极易漏白 */
<div className="bg-white dark:bg-slate-900 text-slate-500 border-gray-200">
  <button className="bg-blue-600 text-white">保存修改</button>
</div>

/* Good：通过 @theme inline 映射后消费语义工具类（详见 archetypes-and-theming.md） */
<div className="bg-surface text-text-muted border-border">
  <button className="bg-primary text-primary-fg hover:bg-primary-hover active:bg-primary-active">
    保存修改
  </button>
</div>
```

### 4. `hsl-wrap-var` — 禁止用 `hsl()` 包裹完整 HEX 变量

```css
/* Bad：tokens.css 提供的是完整 #0F172A，再包 hsl() 会导致整条声明失效 */
.heading { color: hsl(var(--color-text)); }

/* Good：直接消费完整变量值 */
.heading { color: var(--color-text); }
```

### 5. `outline-none-no-focus` — Tailwind v4 `outline-hidden` 与正宽度 `focus-visible:outline-2`

```tsx
/* Bad 1：使用 Tailwind v4 outline-hidden 或 outline-none，却缺少正宽度焦点绘制 */
<button className="outline-hidden">保存草稿</button>
<button className="outline-none focus-visible:outline-focus">仅改颜色但宽度仍为 0</button>

/* Bad 2：CSS 隐藏轮廓但未在同选择器补齐 :focus-visible */
/* button:focus { outline-style: none; } */

/* Good：移除默认焦点框时，必须在同一控件上绘制正宽度 focus-visible 轮廓与间隙 */
<button className="outline-hidden focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus">
  保存草稿
</button>
<button className="outline-none focus-visible:outline-[length:var(--focus-width)] focus-visible:outline-offset-[var(--focus-offset)] focus-visible:outline-focus">
  保存草稿
</button>
```

### 6. `active-scale` — 禁止按钮按下缩放

```tsx
/* Bad：按下缩水引起视觉抖动 */
<button className="bg-surface active:scale-95">导出清单</button>

/* Good：用 2.0 拉大步进后的 active 表面色或边界色即时反馈 */
<button className="bg-surface hover:bg-surface-hover active:bg-surface-active border border-control-border hover:border-control-border-hover active:border-control-border-active">
  导出清单
</button>
```

### 7. `placeholder-opacity` — 禁止占位文字叠加透明度

```tsx
/* Bad：Tailwind 斜杠透明度或 opacity-50 会把占位文字对比度压垮 */
<input className="placeholder:text-muted-foreground/50" placeholder="按名称或编号检索" />
<input className="placeholder:text-[var(--color-text-placeholder)]/60" placeholder="按名称或编号检索" />

/* Good：使用 2.0 独立不透明 text-placeholder + opacity-100（WCAG ≥4.5 且 APCA ≥45） */
<input className="placeholder:text-text-placeholder placeholder:opacity-100" placeholder="按名称或编号检索" />
```

### 8. `control-uses-decorative-border` — 必要控件轮廓禁止借用 `var(--border)`

```tsx
/* Bad：--border / --color-border 是 1.23:1 / 1.32:1 装饰分割线，用作输入框或次按钮轮廓不可辨 */
<Input className="border-[var(--border)]" />
<button className="border border-border bg-surface">取消</button>

/* Good：必要交互控件轮廓消费 control-border 三态；普通区块分隔线继续用 border-border */
<Input className="border border-control-border hover:border-control-border-hover focus-visible:border-control-border-active" />
<button className="border border-control-border hover:border-control-border-hover active:border-control-border-active bg-surface hover:bg-surface-hover active:bg-surface-active">
  取消
</button>
<hr className="border-t border-border" />
```

### 9. `fixed-table-row-height` — 表格行禁止锁死固定高度

```tsx
/* Bad：h-10 / height: 40px 在长中文折成两行时裁切文字 */
<TableRow className="h-10 overflow-hidden">
  <td>跨区域容灾备份策略与自动切换演练记录</td>
</TableRow>

/* Good：用 min-height 承载 40px 最小行高，多行中文自然撑开 */
<TableRow>
  <td className="py-2 px-3">
    <div className="min-h-[var(--table-row-h)] flex items-center">
      跨区域容灾备份策略与自动切换演练记录
    </div>
  </td>
</TableRow>
```

### 10. `icon-button-no-label` — Lucide 图标按钮、Radix `*Trigger` 与纯图标链接

```tsx
/* Bad 1：Lucide 自闭合单图标组件无 Icon 后缀，极易漏掉可访问名称 */
<Button size="icon"><Trash2 className="size-4" /></Button>

/* Bad 2：Radix Trigger 未带 asChild 时自身渲染为 <button>，缺少名称 */
<DialogTrigger><SlidersHorizontal className="size-4" /></DialogTrigger>
<DropdownMenuTrigger><MoreHorizontal className="size-4" /></DropdownMenuTrigger>

/* Bad 3：纯图标链接缺少可访问名称 */
<Link href="/settings"><Settings className="size-4" /></Link>

/* Good：赋予准确动作名称，装饰图标标 aria-hidden="true"；Radix asChild 转发到具名子按钮 */
<Button size="icon" aria-label="删除该条记录">
  <Trash2 className="size-4" aria-hidden="true" />
</Button>

<DialogTrigger asChild>
  <Button size="icon" aria-label="打开筛选弹窗">
    <SlidersHorizontal className="size-4" aria-hidden="true" />
  </Button>
</DialogTrigger>

<DropdownMenuTrigger aria-label="更多行操作">
  <MoreHorizontal className="size-4" aria-hidden="true" />
</DropdownMenuTrigger>

<Link href="/settings" aria-label="系统设置">
  <Settings className="size-4" aria-hidden="true" />
</Link>
```

### 11. `glassmorphism-backdrop` — 禁止玻璃拟态模糊表面

```tsx
/* Bad：半透明模糊导航/弹层破坏可读性且违反 §2.5 硬红线 */
<header className="backdrop-blur-md bg-surface/75">导航</header>

/* Good：实色语义表面 + 单条 border 分隔；弹层用 surface-elevated + shadow-overlay */
<header className="bg-surface border-b border-border">导航</header>
```

## 行内豁免语法与有效边界

行内豁免格式为 `frontend-standard-ignore: <rule[,rule2]|all> (<具体、可验证的理由>)`，放在命中行同行或紧邻上一行的源语言注释中（CSS `/* ... */`、JS/TS `// ...`、JSX `{/* ... */}`、HTML `<!-- ... -->`）。**括号内理由为空或缺失括号均无效**，且不能隔空行生效。

```css
/* Good：写明具体可验证的复验结论 */
.data-row {
  height: 40px; /* frontend-standard-ignore: fixed-table-row-height (原生 tr 在两行中文样本中实测撑开至 62px，未裁切) */
}

/* Bad：空理由或放进普通字符串字面量，均不会被识别为有效豁免，规则仍会被报出 */
.table-row { height: 40px; /* frontend-standard-ignore: fixed-table-row-height () */ }
```

## 跨组件最终 DOM 复验步骤

静态审计命中只是**源码线索**；无论命中还是零命中，合并前都须在浏览器中完成以下跨组件复验：

1. **焦点继承与穿透复核**：若封装的 `<Button>` 公共基类已在全局样式表声明 `:focus-visible`，业务侧覆盖 `outline-none` 时须用 `Tab` 实测焦点环是否被覆盖、被父容器 `overflow: hidden` 裁切或被 sticky 底栏遮挡，并在 `forced-colors: active` 下复验。
2. **Radix `asChild` 与可访问性树复核**：打开浏览器无障碍树面板（Accessibility Tree），逐一检查所有图标按钮、折叠触发器、`*Trigger asChild` 转发后的最终 `<button>` / `<a>` 节点，确认计算 `Name` 非空且描述具体动作。
3. **搜索框双重外框与深色态复核**：带前置图标的搜索框须区分外层容器与内部 `<input>`，仅保留一处 `control-border` 并将 `:focus-within` / `:focus-visible` 落在外层容器；同时检查多层级选中行在浅/深主题下是否保留四层文字/徽标色阶，以及次按钮轮廓是否清晰可辨。
4. **逐项登记证据**：每条未豁免命中均记录 `path:line`、规则 ID、条款号、实测计算样式/可访问性树结果与最小修复。
