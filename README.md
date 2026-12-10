# 前端与 VI 规范

已发布稳定版 **v1.0.0**（2026-11-23，规范内容版本 **1.0**）。`main` 正在筹备 **v1.1.0**，对应规范内容版本 **1.1**。固定版本入口将在正式发布后切换。

本规范提供低饱和石板蓝的浅深语义令牌、组件与页面规则、VI 与验收要求，适用于不同框架与开发 AI。

## 固定版本入口

- 仓库：https://github.com/CosmoGao/frontend-standard
- 发布与整包下载：https://github.com/CosmoGao/frontend-standard/releases/tag/v1.0.0
- 主规范原始 Markdown：https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md
- 主规范 GitHub 文件页：https://github.com/CosmoGao/frontend-standard/blob/v1.0.0/FRONTEND-SPEC.md
- 直接下载规范 ZIP：https://github.com/CosmoGao/frontend-standard/releases/download/v1.0.0/frontend-standard-v1.zip

外部 agent 引用 SHOULD 固定 `v1.0.0`，不要无意跟随 `main` 的后续变化。公开网页不保证每个 AI 工具能自动读取；raw 不可访问时尝试同版本 GitHub 文件页，或由有网络能力的环境下载到本地，再读取完整文件。

## 使用稳定版 v1.0.0

**复制给其他 agent：**

> 请先完整读取 https://raw.githubusercontent.com/CosmoGao/frontend-standard/v1.0.0/FRONTEND-SPEC.md ，再按其中的前端与 VI 规范实施本次授权任务；复用现有组件与语义令牌，保留产品名称/logo，遵循更高优先级项目指令，完成后逐项验收。若无法读取该链接，请明确说明并改读同版本 GitHub 文件页或请求提供本地文件，不得声称已读取。

**只给 AI 一个文件：**下载或上传 `FRONTEND-SPEC.md`。该文件自包含全部关键颜色、尺寸与规则。

**本地 vendor：**下载 Release 的 ZIP，解压后将其中 `frontend-standard-v1/` 的内容放入业务仓库 `docs/frontend-standard/`。把 `AI-INSTRUCTIONS.md` 的引用片段合并追加进已有 `AGENTS.md` / `CLAUDE.md` / 开发工具规则文件，**不能覆盖原文件**，不能凌驾既有高优先级指令。仅加入文档不自动修改业务页面，实施范围以当次任务授权为准。

**下载示例：**在自己的项目目录执行以下命令；不会自动改项目规则或覆盖现有文件。

```bash
curl -fL https://github.com/CosmoGao/frontend-standard/releases/download/v1.0.0/frontend-standard-v1.zip -o frontend-standard-v1.zip
unzip -t frontend-standard-v1.zip
# 确认目标目录后再解压，将规范目录内容放到 docs/frontend-standard/。
```

安装/绑定变量示例（路径按业务项目实际目录调整）：

```css
/* 相对路径以项目目录为准；无需安装额外运行库。 */
@import "./docs/frontend-standard/tokens.css";
body {
  background:var(--color-bg); color:var(--color-text);
  font-family:var(--font-sans);
  font-size:var(--font-size-body); line-height:var(--line-height-body);
}
/* 组件也必须绑定尺寸、状态和边界；此处只是最小接入。 */
```

```js
// 应用唯一主题状态驱动 html；用户选择可持久化，系统仅作初始回退。
document.documentElement.dataset.theme = 'dark'; // 'light' | 'dark'
```

变量文件不施加reset、不实现组件；主题必须设在`html`，不依赖隐式`.dark`。颜色是完整HEX，直接`var()`，不要再套`hsl()`。窄屏字号/44px目标需应用按规范绑定；不能只导入变量就宣称完成。

## 在项目中使用 1.1

从本规范的 `main` 检出目录执行以下命令。示例业务项目位于相邻的 `../my-app`。Python 工具仅使用标准库。

### 安装 Agent Skill 与选择模式

对支持项目级 `.agents/skills/` 的工具，可把 Skill 与它引用的同版文件一起安装到业务项目。重新加载项目后，按名称调用 `frontend-standard`。

```bash
python3 scripts/sync.py --source . --target ../my-app --dest .agents/skills/frontend-standard --no-agent-files
```

支持仓库插件的工具也可加载整个本地检出目录。插件发现入口和根 Skill 的关系见下表。手动调用时，让 Agent 读取安装目录中的 `SKILL.md`，选择模式并按入口索引选读专项参考。

- **Implement** 示例：“用 frontend-standard 的 Implement 模式实现列表筛选，沿用项目组件与语义令牌，按清单记录浅深主题和键盘操作结果。”
- **Design Review** 示例：“用 frontend-standard 的 Design Review 模式独立只读审查列表筛选，按条款、文件行号及测量结果列出问题，同时列出 What works 与待复验项。”

### 同步业务副本

默认目的地为业务项目的 `docs/frontend-standard/`。预览后用同一组来源、目标和规则文件参数执行同步或检查。

```bash
python3 scripts/sync.py --source . --target ../my-app --dry-run
python3 scripts/sync.py --source . --target ../my-app
python3 scripts/sync.py --source . --target ../my-app --check
```

同步前脚本会校验来源的 `MANIFEST.sha256`。默认维护项目根 `AGENTS.md` 的受管块，同时接入两种规则文件可追加 `--agent-file AGENTS.md --agent-file CLAUDE.md`。内容相同时再次运行会保留文件内容和修改时间。`--check` 遇到漂移返回非零，附带 `--source` 会同时检查来源版本。

固定到已发布的 **v1.0.0** 时，用当前检出目录提供的脚本读取该标签归档。以下示例预览此版本的文件，确认后移除 `--dry-run` 即可同步。1.1 的 Skill 和审计器随 1.1 副本提供。

```bash
python3 scripts/sync.py --version v1.0.0 --target ../my-app --dry-run
```

## 目录

| 文件 | 用途 |
|---|---|
| FRONTEND-SPEC.md | 自包含主规范，16 章，含 VI、全部令牌表和生成式交互规则 |
| AI-INSTRUCTIONS.md | 可复制提示、跨AI工具接入片段与交付格式 |
| tokens.json | 自定义机器结构的共享值和浅深色 |
| tokens.css | 可直接import的CSS变量与data-theme覆盖 |
| project-brand.json | 保留产品独立标识的空配置示例，不是定稿品牌 |
| CHECKLIST.md | 实施前后/宽窄屏/深色/键盘/截图验收 |
| SKILL.md | Implement / Design Review 入口与五份专项参考索引 |
| references/*.md | 审查方法、源码核查、AI 交互、动效与排版、文案与工艺 |
| skills/frontend-standard/SKILL.md | 插件内的技能发现入口，引导至根 SKILL.md |
| .claude-plugin/plugin.json | Claude 插件元数据与 Skill 位置 |
| .agents/plugins/marketplace.json | 插件市场本地来源、安装策略与元数据 |
| validate.py | 令牌与规范校验、源码审计及分发清单检查 |
| scripts/sync.py | 预览、同步与检查业务副本和受管规则块 |
| tests/ | 校验器与同步工具的标准库单测及端到端测试 |
| .github/workflows/validate.yml | PR 和 main 推送时执行校验、漂移检查与测试 |
| VALIDATION.md | 颜色实算摘要与范围说明 |
| validation-results.json | 每个合法颜色组合实数与文件一致性断言 |
| MANIFEST.sha256 | 19 项分发文件的 SHA-256 清单，按 POSIX 相对路径排序 |
| AGENTS.md | 本规范仓库自身的agent维护要求 |
| CHANGELOG.md | 已发布版本与筹备中的变更记录 |
| LICENSE | Apache-2.0 许可证全文 |

## JSON 结构与映射

`tokens.json` 是本包 **project-semantic-tokens-v1 自定义结构**，不是 DTCG 文件，也不是 shadcn 配置，可写适配器消费：

```text
meta: {name, version, date, timezone, format, description}
shared: { tokenName: CSS字符串 }
themes:
  light: { semanticColorName: "#RRGGBB" 或遮罩 "#RRGGBBAA" }
  dark:  { 同一组semanticColorName: 对应HEX }
```

- `shared.control-h = "36px"` → CSS `--control-h:36px`；数字型字重/层级也是字符串，以CSS可直接消费为准。
- `themes.light["text-muted"]` → `--color-text-muted`，所有颜色键均加`color-`前缀。
- 深浅键必须完全相同。shared不分主题；尺寸中px可由项目适配为等值rem，保留浏览器缩放。
- 状态`X`为实心填色，`X-fg`为其上文字，`X-subtle`/`X-on-subtle`为浅底容器组合；`X-text`为中性背景上的说明文字。
- `border`只用于装饰线，`control-border`及hover/active用于必要控件轮廓。禁用值只给真正禁用控件。
- shadow-overlay带透明度；overlay为HEX8，未泛化计算任意底图叠加。图表颜色不保证彼此之间的对比度。
- 主规范第14章给出shadcn语义别名映射；已有HSL通道式模板必须同时调整消费方式，不能把完整HEX误当通道。

## 校验与证据

```bash
python3 validate.py
python3 validate.py --check-manifest
python3 -m unittest discover -s tests -v
```

在规范仓库根目录执行上述命令。默认校验重新生成 `VALIDATION.md` 和 `validation-results.json`，实算 166 个颜色组合，同时检查文件一致性、Skill 索引、插件与公开安全规则。维护者确认分发文件及报告的变更后，运行 `python3 validate.py --update-manifest` 刷新清单，再以 `--check-manifest` 核对。

业务项目接入 **1.1** 后，在业务项目根目录运行以下命令。将 `src` 换成实际前端源码目录。

```bash
python3 docs/frontend-standard/validate.py --vendor --no-write
python3 docs/frontend-standard/validate.py --audit-src src
```

`--vendor --no-write` 校验分发副本并保留报告，跳过仓库级插件检查。`--audit-src <dir>` 只读扫描九类源码问题，可加 `--json`。退出码 0 表示无命中，1 表示有待复核的线索，2 表示参数或路径错误。按 `CHECKLIST.md` 核对实际渲染、键盘和业务流程，并对项目新增的颜色组合单独实算。

[修订] 装饰border在表面上不足非文本3:1，已新增浅色`#64748B`、深色`#94A3B8`的control-border，保留原装饰线；hover/active/disabled显式定义，placeholder不降透明度。浅色active表面使用`#EDF2F7`，避免链接/状态说明在更深背景上不足4.5:1。

## 品牌可配置项

本包没有已确认的新品牌名/标志，不输出伪造正式logo；`project-brand.json`中的null由各项目现有产品信息补齐。字标、横向组合、安全区、最小尺寸、深浅底、图标/插图/图片、应用图标、favicon要求见主规范第2章。安全区0.25S等是新建议值，可用正式品牌指南覆盖，但必须满足显示与无障碍门槛。产品名、logo资产路径、项目字段/栏目为可配置项，不阻塞采用本规范。主题覆盖要批准、补齐全部关联状态并复验。

## 来源与决策状态

- [沿用] 作者历史风格选型中的 B 石板蓝与密度/布局原则，提炼为跨项目基线。
- [参考] 既有清册静态示例仅用于形态与模板讨论，不绑定其他项目的业务字段。
- [历史调研] 2026-11-21（中国标准时间，UTC+8）的内部设计系统调研提供语义分层思路；本发布版未重新核验第三方包最新 API 或许可证。
- [细化/修订] 本规范新增 VI 建议、完整组件状态、响应式、工程接入与 control-border 约束，不冒充已有项目实测结果，也不宣称某开源库的官方现成主题。内部历史材料不是本仓库运行或读取依赖。

## 使用与许可状态

本仓库自 v1.1.0 筹备版起采用 **Apache-2.0**。使用第三方库、图标、字体或图片时仍需分别遵守其适用条款。[许可证全文](LICENSE)

复制规范不会自动授权发送、部署、改库或更换品牌；开发仍按当次项目任务与权限执行。
