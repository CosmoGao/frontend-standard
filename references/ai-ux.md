# 生成内容的交互与恢复

从 [Skill 入口](../SKILL.md) 设计或验收生成式功能时，对照[主规范](../FRONTEND-SPEC.md) §16 走完以下生命周期、令牌契约与代码范式。原则：用户输入、已有正文与 AI 生成草稿三者分离，只在用户明确「采用」后写入正式内容。

## 1. 生成任务 7 阶段生命周期

| 生命周期 | 用户看到什么 | 可执行的操作与状态转换 |
|---|---|---|
| 就绪 | 已选原文、目标章节与具体动作按钮（如「生成摘要」） | 修改输入范围，或发起生成。 |
| 排队 / 提取 | 真实阶段动词「等待生成资源…」「正在抽取正文…」 | 点击「停止生成」；可离开当前区继续浏览/编辑，返回后接续查看。 |
| 流式生成 | 「正在生成第 2 节…」，已产生内容包在 `ai-subtle` 草稿容器内 | 继续编辑其他章节；点击「停止生成」后立即中断且拒收晚到片段。 |
| 已停止 | 「已停止，保留 1 个完整段落」，末段标明未完成 | 保留输入与已有片段，支持手改或仅重新生成未完成段。 |
| 局部失败 | 「第 2 节生成失败」，列出可核实原因与已保留范围 | 仅重试第 2 节并复用上下文；防重复点击产生并发重复候选。 |
| 待采用 | `ai-*` 来源徽标 + 并列/逐段原稿与候选稿差异对比 | 采用、局部手改或保留原稿；若后台生成期间原稿被改，先基于最新原稿重算差异。 |
| 已采用 | 褪去 `ai-subtle` 草稿态融入正式正文，保留来源记录与「回退原稿」 | 回退本次替换，其他章节及其手动编辑不受影响。 |

## 2. AI 来源徽标与草稿容器（Bad vs Good）

AI 来源语义独立于主色（`primary`）和状态色（`success`/`info`/`warning`），MUST 消费 2.0 专属 `ai-subtle` / `ai-text` / `ai-border` 令牌。

### Bad（拿主色或信息色混标 AI，草稿正文误用 `ai-text` 降低长文可读性）

```html
<!-- Bad：借用 info 徽标无法区分普通提示与 AI 来源；草稿正文整段染紫降低阅读舒适度 -->
<section style="background: var(--color-info-subtle); color: var(--color-ai-text);">
  <span>提示</span>
  <p>以下为生成的整段摘要内容……</p>
</section>
```

### Good（可复制 HTML/CSS 样板：徽标用 `ai-*`，草稿正文用 `text`/`text-muted`）

```html
<section class="ai-draft" aria-label="AI 摘要草稿">
  <header class="ai-draft__header">
    <span class="ai-badge">
      <svg class="ai-badge__icon" aria-hidden="true" viewBox="0 0 16 16"></svg>
      AI 摘要
    </span>
    <span class="ai-draft__meta">草稿 · 尚未写入正文 · 模型与时间见详情</span>
  </header>

  <div class="ai-draft__body">
    <p>第 1 节摘要正文保持常规 <code>--color-text</code>，在浅深 <code>ai-subtle</code> 上均满足 APCA ≥75 Lc。</p>
  </div>

  <!-- 独立温和播报区：只在阶段变化时更新，严禁把 aria-live 挂在上面的流式正文区 -->
  <p class="ai-draft__status" role="status" aria-live="polite" aria-atomic="true">
    正在生成第 2 节（已完成 1/3 节）…
  </p>

  <footer class="ai-draft__actions">
    <button type="button" class="btn-secondary">停止生成</button>
    <button type="button" class="btn-primary" disabled>采用到正文</button>
  </footer>
</section>
```

```css
.ai-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  height: 22px;
  padding: 0 8px;
  border-radius: var(--radius-badge);
  border: 1px solid var(--color-ai-border);
  background: var(--color-ai-subtle);
  color: var(--color-ai-text);
  font-size: var(--font-size-small);
  line-height: 1.3333;
  font-weight: var(--font-weight-label);
}

.ai-draft {
  background: var(--color-ai-subtle);
  border: 1px solid var(--color-ai-border);
  border-radius: var(--radius-card);
  padding: var(--space-4);
  color: var(--color-text);
}

.ai-draft__header {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-3);
}

.ai-draft__meta,
.ai-draft__status {
  color: var(--color-text-muted);
  font-size: var(--font-size-small);
  line-height: var(--line-height-small);
}

.ai-draft__body {
  color: var(--color-text);
  font-size: var(--font-size-body);
  line-height: var(--line-height-body);
}

.ai-draft__actions {
  display: flex;
  gap: var(--space-2);
  margin-top: var(--space-3);
}
```

## 3. 流式中止防晚到写回与 `aria-live` 阶段播报（Bad vs Good）

### Bad（无 `AbortController` 守卫、晚到片段覆盖已停止状态、逐字播报轰炸读屏）

```tsx
/* Bad 1：停止只改 UI 标志，底层 stream 未 abort 且晚到 chunk 继续追加 */
/* Bad 2：把 aria-live="polite" 挂在流式正文上，每吐 1 个 token 就打断读屏 */
/* Bad 3：生成完成强行 focus() 抢走用户正在编辑另一章节的键盘焦点 */
async function badGenerate() {
  setPhase('loading');
  for await (const chunk of streamSummary()) {
    setDraft((prev) => prev + chunk); // 停止后晚到数据仍写回
  }
  draftRef.current?.focus(); // 抢焦点！
}
return <div aria-live="polite">{draft}</div>;
```

### Good（`AbortController` + `runId` 双守卫、静默正文 + 阶段播报、零抢焦点）

```tsx
function useSectionStream() {
  const controllerRef = useRef<AbortController | null>(null);
  const runIdRef = useRef(0);
  const [phase, setPhase] = useState<'idle' | 'extracting' | 'streaming' | 'stopped' | 'error' | 'ready'>('idle');
  const [announcement, setAnnouncement] = useState('');
  const [draft, setDraft] = useState('');

  const start = async (sectionId: string, baseRevision: number) => {
    // 防止重复点击产生并发双请求
    if (phase === 'extracting' || phase === 'streaming') return;
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    const runId = ++runIdRef.current;

    setPhase('extracting');
    setAnnouncement('正在抽取正文…');
    try {
      const stream = await fetchSummaryStream(sectionId, { signal: controller.signal, baseRevision });
      if (controller.signal.aborted || runId !== runIdRef.current) return;

      setPhase('streaming');
      setAnnouncement('正在生成第 2 节摘要…');
      for await (const chunk of stream) {
        // 双重守卫：停止或新任务启动后，任何晚到分片一律丢弃
        if (controller.signal.aborted || runId !== runIdRef.current) return;
        setDraft((prev) => prev + chunk);
      }
      if (controller.signal.aborted || runId !== runIdRef.current) return;
      setPhase('ready');
      setAnnouncement('第 2 节 AI 摘要草稿已就绪，请先核对差异再决定是否采用。');
    } catch (err) {
      if (controller.signal.aborted || runId !== runIdRef.current) return;
      setPhase('error');
      setAnnouncement('第 2 节生成失败，已保留已完成内容，可单独重试该节。');
    }
  };

  const stop = () => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    runIdRef.current += 1;
    setPhase('stopped');
    setAnnouncement('已停止生成，保留已生成片段并标明未完成。');
  };

  return { phase, draft, announcement, start, stop };
}
```

> 验收要点：生成进行中编辑另一章节，再点击「停止生成」或触发局部重试，确认被编辑章节保持手改内容、未发生焦点跳转、停止后不再有迟到字符追加。

## 4. 局部重试、版本 Diff 回退与高风险写入确认

### 局部重试与版本冲突保护

- **按段隔离状态**：每节记录 `{ originalText, originalRevision, draftText, status }`；第 2 节失败时仅重试第 2 节，保留第 1/3 节及用户手改。
- **采用前检测并发手改**：若 `currentSection.revision !== draft.baseRevision`，不得静默覆盖，必须先基于最新 `currentSection.text` 重新呈现差异对比。
- **采用后单段回退**：采用写入正式正文的同时压入版本快照（`previousText` + `source: 'ai'`），移除 `ai-subtle` 草稿态，提供键盘可达的「回退此次替换」，回退仅还原该节不影响其他章节。

### 高风险写操作前置预览（Bad vs Good）

```tsx
/* Bad：一键执行或仅给模糊弹窗「确认执行 AI 建议？」 */
<AlertDialog>
  <p>确认应用 AI 生成的修改吗？</p>
  <button autoFocus onClick={applyAll}>确定</button>
</AlertDialog>

/* Good：列出对象/数量/旧值→新值/接收方/可恢复性；默认焦点在取消；预览变更则失效 */
<Dialog role="alertdialog" aria-labelledby="ai-write-title" aria-describedby="ai-write-desc">
  <h2 id="ai-write-title">确认对外发送周报并更新 2 项配置</h2>
  <p id="ai-write-desc" className="text-text-muted">
    以下操作包含不可撤回的外部通知，请核对本次预览快照（版本 #{preview.snapshotVersion}）：
  </p>
  <dl className="bg-surface-subtle rounded-[var(--radius-control)] p-3 text-sm">
    <dt className="text-text-muted">接收方与范围</dt>
    <dd className="text-text">项目公告频道（32 名成员）· 不可撤回</dd>
    <dt className="text-text-muted mt-2">配置变更（旧值 → 新值）</dt>
    <dd className="text-text font-mono">digest_window: 7d → 14d</dd>
  </dl>
  <div className="flex justify-end gap-2 mt-4">
    <button ref={cancelRef} type="button" className="btn-secondary" onClick={onCancel}>
      取消
    </button>
    <button
      type="button"
      className="btn-danger"
      disabled={preview.isStale || submitting}
      onClick={() => onConfirm(preview.snapshotVersion)}
    >
      发送并更新配置
    </button>
  </div>
</Dialog>
```

> 验收要点：① 点「取消」核实后台产生 **0 次**写入；② 变更接收方或配置项后旧 `snapshotVersion` 自动失效，必须重新预览确认；③ 完成后报告实际成功与部分失败范围。

## 5. 无 AI 时的降级验收矩阵

分别模拟以下 3 种状态，确认仅停用依赖生成服务的按钮，核心浏览、检索、手动编辑与保存均 **100% 可用**：

| 故障/降级场景 | 仅在生成入口展示的内容 | 必测手动基线路径 |
|---|---|---|
| 配额耗尽 | 说明具体配额原因与已知恢复时间（不编造时间） | 找回已有草稿 → 手动编辑 → 保存成功 |
| 服务中断 / 超时 | 说明当前服务不可达，提供可用的「重试生成」入口 | 浏览列表 → 检索筛选 → 打开详情手改保存 |
| 用户主动关闭 AI | 说明已关闭生成辅助，提供直达设置的「重新启用」入口 | 隐藏/静默生成入口，全程手动完成主任务无阻断 |
