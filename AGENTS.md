# 本规范仓库的 Agent 维护要求

1. 修改本规范前完整读取 `FRONTEND-SPEC.md`、`AI-INSTRUCTIONS.md`、`README.md`、`CHECKLIST.md` 和 `SKILL.md`。按任务读取并同步维护全部 **6 份 `references/*.md`**（`archetypes-and-theming.md`、`code-audit.md`、`ai-ux.md`、`motion-and-typography.md`、`writing-and-craft.md`、`review-guide.md`）、`SKILL.md`（严守 `≤400` 行）双向索引、插件桥接入口和 `tests/` 中的相关用例。这些文件服务于规范自身及其被授权的引用项目，不覆盖更高优先级指令。
2. 保持规范说明、`tokens.json`（`v2` 单一真源，含 `shared`、`themes.light/dark` 颜色与分主题阴影 `shadow-*`、`media` 偏好覆写）与 `tokens.css` 双向一致；任何颜色/尺寸变更必须有明确决策与浅深映射，不擅自更改 VI 或产品标识。
3. 在仓库根目录运行完整门禁：`python3 validate.py`（382 组 WCAG 2.x + W3 APCA `0.0.98G-4g` 双指标、高对比三态单调性、6 份参考索引、插件去重与公开安全扫描），再运行 `git diff --exit-code VALIDATION.md validation-results.json` 检查报告无漂移、`python3 validate.py --check-manifest` 核对 **20 项**分发清单，以及 `python3 -m unittest discover -s tests -v`。新增组合、审计规则或同步选项应同步扩展测试。该校验不构成整站无障碍认证。
4. 更新发布时同步 `CHANGELOG.md`、固定版本链接、校验报告、`MANIFEST.sha256`（20 项）和 Release ZIP；既有已发布版本（如 `v1.0.0`）及其历史记录未经明确授权不得改写。
5. 公开内容不得含内部域名（含私有后缀与内网/回环/CGNAT IP）、个人机器绝对路径、内部工单编号、真实业务数据或密钥。只提交本规范必要文件。
6. 维护标准 `Apache-2.0` 许可证。未经明确授权不得改为其他开源协议、修改授权范围、改写已发布的历史版本（如 `v1.0.0`）、直推 `main`、公开打 tag 或发布 GitHub Release。
7. 报告更改文件、校验命令/结果、偏离和未验证项；规则片段供业务项目合并使用，不覆盖已有项目规则。
