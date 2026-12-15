# 边框与标签预算、文案闭环及装饰裁减

从 [Skill 入口](../SKILL.md) 落实界面视觉克制、精准文案与交互确定性时，对照[主规范](../FRONTEND-SPEC.md) §2.5、§4、§6、§9–11 与 §16.4 执行以下量化预算与正反对照。

## 1. 边框预算与静默默认态（Border Budget & Quiet Defaults）

主层级应由留白（4/8 间距序列）与表面阶（`bg` / `surface` / `surface-subtle` / `surface-elevated`）建立，而非堆砌线框。

### Bad（套娃卡片 + `ghost` 悬停弹出实线框 + 满屏 `control-border`）

```tsx
/* Bad 1：卡片内继续嵌套带框子卡片（套娃盒），制造高噪点铁丝网线框 */
<section className="bg-surface border border-border rounded-[var(--radius-card)] p-4 space-y-3">
  <div className="bg-surface border border-border rounded-[var(--radius-control)] p-3">基础信息</div>
  <div className="bg-surface border border-border rounded-[var(--radius-control)] p-3">关联告警</div>
</section>

/* Bad 2：ghost 或文字按钮在悬停/按下时弹出实线边框，造成视觉跳动 */
<button className="px-2.5 h-8 rounded-[var(--radius-control)] border border-transparent hover:border-control-border">
  筛选
</button>
```

### Good（温和面差与单条分隔线 + 静默无框 `ghost` 仅切背景色）

```tsx
/* Good 1：卡片内用留白、surface-subtle 凹槽或单条 border 分隔，绝不套娃 */
<section className="bg-surface border border-border rounded-[var(--radius-card)] p-4 divide-y divide-border">
  <div className="pb-4">基础信息</div>
  <div className="pt-4">
    <div className="bg-surface-subtle rounded-[var(--radius-control)] p-3">关联告警摘要</div>
  </div>
</section>

/* Good 2：ghost 默认无框，hover/active 严禁弹出实线边框，仅切 surface-hover/active */
<button
  type="button"
  className="px-2.5 h-8 rounded-[var(--radius-control)] border-0 bg-transparent text-text hover:bg-surface-hover active:bg-surface-active focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-focus"
>
  筛选
</button>
```

> 边框约束：`control-border` 仅用于输入框、文本域、原生选择控件、次按钮与复选框/单选框；普通容器与设置项分组仅用留白或单条 `1px solid var(--color-border)`。

## 2. Badge / Tag 量化预算（单卡 `≤3` 个）与 `12px` 边界

微徽标规格固定为：`font-size: 0.75rem`（12px）、`line-height: 1.3333`（16px）、`font-weight: 500`、高度 `22px`、横向内边距 `6–8px`、圆角 `6px`（`--radius-badge`）。

### Bad（满卡贴满 6 个彩色标签；拿 12px 徽标冒充小触控按钮或压扁正文主值）

```tsx
/* Bad：单卡堆 5+ 徽标、状态色乱用、点击区只有 22px 高 */
<div className="flex flex-wrap gap-1.5">
  <button className="h-[22px] text-xs px-2 rounded-full bg-info-subtle text-info-on-subtle">核心</button>
  <span className="text-xs">华东区</span><span className="text-xs">主库</span>
  <span className="text-xs">高可用</span><span className="text-xs">已巡检</span>
</div>
```

### Good（单卡 `≤3` 徽标 + `+N` 折叠；可点击筛选标签走独立按钮目标尺寸）

```tsx
/* Good：最多呈现 3 个关键微徽标，其余折叠为 +N 并在详情/聚焦说明中展开 */
const MAX_BADGES = 3;
const visible = tags.slice(0, MAX_BADGES);
const overflow = tags.length - visible.length;

<div className="flex flex-wrap items-center gap-1.5">
  {visible.map((tag) => (
    <span
      key={tag}
      className="inline-flex h-[22px] items-center rounded-[var(--radius-badge)] bg-surface-subtle px-2 text-xs leading-[1.3333] font-medium text-text-muted"
    >
      {tag}
    </span>
  ))}
  {overflow > 0 && (
    <span
      className="inline-flex h-[22px] items-center rounded-[var(--radius-badge)] bg-surface-subtle px-2 text-xs leading-[1.3333] font-medium text-text-muted tabular-nums"
      title={tags.slice(MAX_BADGES).join('、')}
    >
      +{overflow}
    </span>
  )}
</div>
```

> `12px` 红线：`0.75rem` 仅用于微徽标、次级元信息、非关键时间戳与图表刻度；**正文段落、列表/详情核心字段主值、输入框文字与按钮标签 MUST NOT 压到 `12px`**。

## 3. 跨流程动词闭环（Bad vs Good）

同一操作的入口、进行中、完成反馈与最终对象状态必须使用同一动词，且只报告实际生效范围。

| 入口按钮 | 进行中（保留动作词） | 完成反馈 | 对象或任务结果状态 |
|---|---|---|---|
| 发布说明 | 发布中… | 已发布《使用说明》 | 已发布 |
| 保存草稿 | 保存中… | 已保存草稿 | 草稿已保存 |
| 导出清单 | 导出中… | 已导出 8 条记录 | 已导出，可下载 |
| 复制代码 | — | 已复制（约 2 秒后复原） | 剪贴板已更新 |

- **Bad**：「保存草稿」点击后显示「提交成功」——用户无法判断草稿是否已直接进入审批。
- **Good**：保存草稿仅反馈「已保存草稿」，真正送审使用独立「提交审批」入口并反馈「已提交审批」。

## 4. 撤销 vs 确认决策矩阵

| 影响与可逆性 | 交互策略 | 必须执行的复验 |
|---|---|---|
| 低、中风险且可逆（如归档单条记录、移除筛选） | **立即执行**，在反馈条中提供键盘可达的「撤销归档」 | 仅用键盘触发撤销，核实对象回到原分组、排序位置与计数复原 |
| 可逆但影响范围大（如批量修改 40 条权限） | 先预览对象、数量与变更范围，用户明确确认后执行，并保留恢复入口 | 取消后确认零写入；确认后分别报告成功与失败数量 |
| 不可逆或高风险外发（如永久删除、AI 对外推送） | 模态预览对象、接收方、后果与不可恢复性，确认按钮写具体动作名 | 默认焦点在「取消」或说明上，绝不自动聚焦实心危险按钮 |

## 5. 错误三要素与空值 / 零值区分（Bad vs Good）

**错误三要素**：① 失败的动作与对象；② 可理解的真实原因；③ 可执行的下一步（只承诺实际保留的数据）。

- **Bad**：「操作失败（ERR_502）」——既未说清哪步失败、数据是否丢失，也没给出下一步。
- **Good**：「草稿未保存。网络连接已中断，你刚输入的内容仍保留在当前页面。恢复连接后点击『重试保存』。」

**空值「—」、未配置与零值「0」**：

```tsx
/* Bad：JavaScript 真假判断把数字 0 错误渲染成「—」，掩盖真实业务计数 */
<span>{record.alertCount || '—'}</span>

/* Good：严格区分 null/undefined 与数值 0，确知未配置时显式标明 */
function formatMetric(value: number | null | undefined, configured = true): string {
  if (!configured) return '未配置';
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  return String(value); // 数值 0 明确输出 "0"
}
```

## 6. 无信息增量装饰裁减（4 步交付前自检）

1. **逐项追问信息问题**：给首屏每个视觉区块标出它回答的问题（「有多少条异常」「统计哪个时间窗」「下一步在哪操作」），答不出来的即候选裁减项。
2. **清理模板感噪音**：移除无语义大数字渐变 Hero、无先后依赖的 `01/02/03` 装饰编号、玻璃拟态导航/卡片、登录页氛围光斑。真实步骤流可保留序号。
3. **审查 KPI 真实口径**：
   - **Bad**：首屏塞 4 张红蓝绿紫满底色 KPI 卡，无统计时间窗、无口径说明、强凑虚假百分比。
   - **Good**：保留 2–4 个真正可行动的**中性表面（`surface`）**指标块，写清口径、单位与时间窗，数值启用 `tabular-nums slashed-zero`，仅在真实超阈值异常时用状态色标注。
4. **同视口前后对照**：在相同视口与样本数据下对比裁减前后，确认识别对象、判断异常与执行主操作更快且无信息损失。
