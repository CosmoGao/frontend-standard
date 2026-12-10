# 本规范仓库的 Agent 维护要求

1. 修改本规范前完整读取 `FRONTEND-SPEC.md`、`AI-INSTRUCTIONS.md`、`README.md`、`CHECKLIST.md` 和 `SKILL.md`。按任务读取并同步维护 `references/` 对应条目、入口索引和 `tests/` 中的相关用例。这些文件服务于规范自身及其被授权的引用项目，不覆盖更高优先级指令。
2. 保持规范说明、`tokens.json`、`tokens.css` 一致；颜色/尺寸变更必须有明确决策与浅深映射，不擅自改VI或产品标识。
3. 在仓库根目录运行 `python3 validate.py`，再运行 `git diff --exit-code VALIDATION.md validation-results.json` 检查报告无漂移，并运行 `python3 -m unittest discover -s tests -v`。新增组合应扩展测试。该校验不构成整站无障碍认证。
4. 更新发布时同步 `CHANGELOG.md`、固定版本链接、校验报告、`MANIFEST.sha256` 和 Release ZIP；既有版本未经明确授权不得改写。
5. 公开内容不得含内部链接、个人机器绝对路径、真实业务数据或秘密。只提交本规范必要文件。
6. 维护标准 Apache-2.0 许可证。未经明确授权不得改为其他开源协议、修改授权范围、改写已发布的历史版本（如 `v1.0.0`）、推送、公开打 tag 或发布 GitHub Release。
7. 报告更改文件、校验命令/结果、偏离和未验证项；规则片段供业务项目合并使用，不覆盖已有项目规则。
