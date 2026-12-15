# 颜色与文件一致性校验结果

版本2.0 · 2026-12-15（Asia/Shanghai，UTC+8）

复现：`python3 validate.py`（Python 3 标准库，无第三方依赖）。

- 颜色组合：382/382 通过（含 default 与 prefers-contrast: more）。
- 结构与一致性断言：411/411 通过。
- WCAG 2.x 实测下限：默认文字 4.5818:1（≥4.5:1）；默认非文本 3.0057:1（≥3:1）；高对比轮廓 5.1608:1（≥4.5:1）。
- W3 APCA (`0.0.98G-4g`) 实测 `|Lc|` 下限：常规正文 92.2 Lc（≥75）；次要/链接/按钮/标签 61.3 Lc（≥60）；占位文字 45.8 Lc（≥45）。
- 方法：WCAG 2.x sRGB 相对亮度（线性化阈值0.04045，(L亮+0.05)/(L暗+0.05)）与 W3 APCA (0.0.98G-4g) 双指标校验；不透明组合；未四舍五入值用于判定。
- 范围：计划中合法 token 组合（含 prefers-contrast: more 高对比覆盖），不检查 DOM、真实背景叠加、焦点几何、屏幕阅读器或整站合规。不宣称整站无障碍认证。

## 光学色板 2.0 关键组合双指标实算

| 主题 | 模式 | 组合 | WCAG 2.x | APCA Lc | 门槛（WCAG / APCA） | 结果 |
|---|---|---|---|---|---|---|
| light | default | border / surface | 1.2328:1 | +11.5 Lc | ≥3:1 / 观测 | 装饰线，不充当必要轮廓 |
| light | default | control-border / surface | 3.8481:1 | +66.0 Lc | ≥3:1 / 观测 | 通过 |
| light | default | control-border / surface-active | 3.2002:1 | +53.6 Lc | ≥3:1 / 观测 | 通过 |
| light | default | control-border-hover / surface | 6.3944:1 | +81.8 Lc | ≥3:1 / 观测 | 通过 |
| light | default | danger-border / surface | 5.7372:1 | +76.7 Lc | ≥3:1 / 观测 | 通过 |
| light | default | text / surface | 17.8525:1 | +104.6 Lc | ≥4.5:1 / ≥75 | 通过 |
| light | default | text / surface-active | 14.8468:1 | +92.2 Lc | ≥4.5:1 / ≥75 | 通过 |
| light | default | text-muted / surface-active | 6.3018:1 | +73.9 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | text-placeholder / surface-active | 4.5866:1 | +65.1 Lc | ≥4.5:1 / ≥45 | 通过 |
| light | default | link / surface-active | 5.1702:1 | +67.8 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | primary-fg / primary | 5.1686:1 | -80.2 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | primary / surface-elevated | 5.1686:1 | +74.9 Lc | ≥3:1 / 观测 | 通过 |
| light | default | danger-fg / danger | 5.7372:1 | -82.1 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | danger / surface-elevated | 5.7372:1 | +76.7 Lc | ≥3:1 / 观测 | 通过 |
| light | default | selected-fg / selected-bg | 6.1580:1 | +76.3 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | text / selected-bg | 16.4043:1 | +98.7 Lc | ≥4.5:1 / ≥75 | 通过 |
| light | default | text-muted / selected-bg | 6.9630:1 | +80.5 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | ai-text / ai-subtle | 7.0677:1 | +78.9 Lc | ≥4.5:1 / ≥60 | 通过 |
| light | default | text / code-bg | 16.2960:1 | +98.3 Lc | ≥4.5:1 / ≥75 | 通过 |
| light | default | focus / surface | 5.1686:1 | +74.9 Lc | ≥3:1 / 观测 | 通过 |
| light | prefers-contrast: more | control-border / surface | 7.5777:1 | +86.3 Lc | ≥4.5:1 / 观测 | 通过 |
| light | prefers-contrast: more | control-border-hover / surface | 10.3547:1 | +94.0 Lc | ≥4.5:1 / 观测 | 通过 |
| light | prefers-contrast: more | control-border-active / surface | 17.8525:1 | +104.6 Lc | ≥4.5:1 / 观测 | 通过 |
| dark | default | border / surface | 1.3175:1 | +0.0 Lc | ≥3:1 / 观测 | 装饰线，不充当必要轮廓 |
| dark | default | control-border / surface | 3.8679:1 | -29.5 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | control-border / surface-active | 3.0057:1 | -26.0 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | control-border-hover / surface | 6.5230:1 | -49.3 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | danger-border / surface | 4.3509:1 | -34.6 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | text / surface | 15.5436:1 | -99.3 Lc | ≥4.5:1 / ≥75 | 通过 |
| dark | default | text / surface-active | 12.0787:1 | -95.8 Lc | ≥4.5:1 / ≥75 | 通过 |
| dark | default | text-muted / surface-active | 7.0719:1 | -62.0 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | text-placeholder / surface-active | 5.0690:1 | -45.8 Lc | ≥4.5:1 / ≥45 | 通过 |
| dark | default | link / surface-active | 6.9719:1 | -61.3 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | primary-fg / primary | 4.9976:1 | -79.3 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | primary / surface-elevated | 3.0262:1 | -24.7 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | danger-fg / danger | 4.9611:1 | -78.2 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | danger / surface-elevated | 3.0484:1 | -25.7 Lc | ≥3:1 / 观测 | 通过 |
| dark | default | selected-fg / selected-bg | 8.2148:1 | -65.7 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | text / selected-bg | 13.5219:1 | -97.4 Lc | ≥4.5:1 / ≥75 | 通过 |
| dark | default | text-muted / selected-bg | 7.9168:1 | -63.6 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | ai-text / ai-subtle | 10.4890:1 | -77.4 Lc | ≥4.5:1 / ≥60 | 通过 |
| dark | default | text / code-bg | 16.2960:1 | -99.8 Lc | ≥4.5:1 / ≥75 | 通过 |
| dark | default | focus / surface | 6.6977:1 | -50.7 Lc | ≥3:1 / 观测 | 通过 |
| dark | prefers-contrast: more | control-border / surface | 6.6412:1 | -50.1 Lc | ≥4.5:1 / 观测 | 通过 |
| dark | prefers-contrast: more | control-border-hover / surface | 11.4692:1 | -78.8 Lc | ≥4.5:1 / 观测 | 通过 |
| dark | prefers-contrast: more | control-border-active / surface | 15.5436:1 | -99.3 Lc | ≥4.5:1 / 观测 | 通过 |

## 2.0 修订说明

1. 光学色板精修：将 `control-border` 收敛至浅 `3.85:1` / 深 `3.87:1` 甜区（对 `surface-active` 仍 ≥3.0:1），将高对比留给 `hover` 与 `prefers-contrast: more`（三态严格单调递增、零色相漂移）。
2. 深色表面阶与按钮极性统一：深色表面建立 `bg #0B1120 → surface #131C2E → surface-elevated #1A263D` 三级景深，拉大 `surface-hover → surface-active` 亮度步进；深色实心主/危/成功/信息按钮统一纯白文字且对 `surface` 与 `surface-elevated` 均满足非文本 ≥3.0:1（免灰边补丁），深色悬停统一朝提亮方向演进。
3. 语义令牌与单一真源扩展：100% 保留 v1.1 全部 52 个颜色键与共享键，新增 11 个语义色（`surface-subtle`、`surface-elevated`、`text-placeholder`、`danger-border`、`code-bg/border`、`skeleton-bg/highlight`、`ai-subtle/border/text`）、分主题阴影（`shadow-card/sm/overlay`）、4 个动效令牌与 `media` 偏好真源；`font-mono` 修正字体栈顺序，字号/行高升级为 `rem` 与无单位数值。
4. 双指标与品牌覆写校验：升级为 WCAG 2.x + W3 APCA (`0.0.98G-4g`) 双指标引擎（382 组含 `prefers-contrast: more`），并新增 `python3 validate.py --brand <path>` 支持对自定义覆写 CSS/JSON 执行只读全套校验。

## 校验边界

禁用项为规范例外，不作为通过组合；装饰分割线（`border` / `code-border` / `ai-border`）、遮罩叠加、图表色两两对比不被泛化认证。项目品牌覆盖须使用 `python3 validate.py --brand <path>` 单独实算。实际组件仍需检查可见轮廓、字号、层叠、键盘和读屏。全部合法组合实数和每项文件断言见 validation-results.json。
