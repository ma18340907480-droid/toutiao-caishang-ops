# content/ 内容库结构说明（2026-12-25 统一版）

- 每篇一个文件：`<序号>-<选题编号>-<短标题>.md`（如 `01-A01-存款利息怎么算….md`），序号与发布顺序对应，选题编号与 topics/ 台账一致，发布后与 publish-log.csv 编号对应。
- 每篇文件含：标题、正文、封面与配图方案、资料来源清单、合规自检、用户确认/退回栏。汇总审核包见 `首批10篇审核包.md`。
- 封面图统一放 `covers/`，命名 `cover-<序号>.png`；改图升版本号并改文件名（如 cover-01_v2.png）防缓存。正文配图发布前按方案补齐并核字，同样入 covers/ 或 images/ 并在稿内登记。
- 前 10 篇：逐篇交用户确认，确认记录写回稿件确认栏，未确认不发布（门禁见 Skill SKILL.md）。
- 文章稿模板见 Skill `~/workspace/custom-skills/local-toutiao-ops/templates/article-draft.md`，发布检查单模板见 `templates/publish-checklist.md`。
