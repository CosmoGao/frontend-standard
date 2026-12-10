# 动效与中英文排版

从 [Skill 入口](../SKILL.md) 检查按钮、弹层或混排标题时，依据[主规范](../FRONTEND-SPEC.md) §4、§6、§9、§12–13 记录实际操作与计算样式。

| §4.2 原则 | 实现与复验 |
|---|---|
| 即时按下，无缩放 | 用 `:active` 改变颜色或必要边界，按住时立即可见；移出再松手，应可放弃激活。不要把业务提交绑在 pointerdown 或给按钮加 `scale()`。 |
| 过渡可打断 | 抽屉打开到一半就按 Escape，或在折叠面板关闭中再次点击。复用当前呈现位置直接反向，结束事件须服从最新开关状态。保留输入响应与既有模态焦点规则。 |
| 空间对称与触发锚点 | 从哪一侧进入，就沿原路退回。下方弹出的菜单以贴近触发器的上边缘为原点，翻到上方则改用下边缘。Radix Popover 可用 `transform-origin: var(--radix-popover-content-transform-origin)` 跟随定位。 |
| 高频零多余动效 | 连按快捷键、连续勾选表格、反复切筛选项，焦点、计数和选择立即跟随输入。只在实际异步等待时展示进度。 |

## 三种偏好的 CSS 消费方式

先引入同版本 `tokens.css`。应用组件消费必要轮廓、焦点宽度及间隙；仅靠阴影描边的组件在系统配色下也须有实体轮廓。下例中的类名代表业务组件。

```css
.control, .secondary-action { border: 1px solid var(--color-control-border); }
:focus-visible {
  outline: var(--focus-width) solid var(--color-focus);
  outline-offset: var(--focus-offset);
}
@media (prefers-reduced-motion: reduce) {
  .drawer, .generation-progress { transition: none; animation: none; }
}
@media (forced-colors: active) {
  .control, .secondary-action { border: 1px solid ButtonText; }
  :focus-visible { outline: var(--focus-width) solid Highlight; }
}
```

更高对比度由 `tokens.css` 在变量层处理。仅获单文件规范时，将以下覆盖放在基础主题之后。

```css
@media (prefers-contrast: more) {
  :root, :root[data-theme="light"] { --color-control-border: #475D73; --focus-width: 3px; }
  :root[data-theme="dark"] { --color-control-border: #B0C0D0; }
}
```

开启减少动态效果时，以静态阶段文字承接进度，确保开关面板与回焦逻辑在零时长时仍完成。分别在浅深主题启用更高对比度，测量必要边界对相邻背景 ≥3:1、焦点宽 3px 且留 2px 间隙。再用强制配色检查键盘聚焦与错误边界，并组合开启三种偏好。

## 光学排版

正文启用 `font-optical-sizing: auto`。中文正文及标题 MUST 保持 `letter-spacing: 0`。仅 ≥20px 的拉丁标题片段或核心指标数字允许轻微负字距，例如 `-0.015em`。在「季度报告 Q4」中只为符合字号条件的 Q4 单独设置；窄屏降至 16px 时恢复 0，避免标题容器将负字距传给中文。表格需要数字纵向对照时用 `font-variant-numeric: tabular-nums`。

检查桌面正文 14/22px、窄屏正文和输入 16/24px，分别读取混排片段的计算字距；在 200% 缩放下复验中文换行、数字对齐和控件高度。
