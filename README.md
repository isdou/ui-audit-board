# UI Audit Board

把真实界面截图、参考图、提案和修后截图放在同一张可离线打开的审阅画布上。点图上的标记可以选择「按方案改」「保留现状」「另改」，填写备注并导出反馈。工具使用 Python 3 标准库生成 HTML。

## 安装

将本仓库克隆到支持 Agent Skills 的客户端技能目录。例如 Codex：

```sh
git clone https://github.com/isdou/ui-audit-board.git ~/.codex/skills/ui-audit-board
```

已有同名技能时请先保留自己的修改。也可以直接在仓库目录使用生成器。

## 使用

向 Agent 提出“用 ui-audit-board 对比这些页面并给出改进稿”，或按 [manifest 说明](references/manifest.md) 准备截图与 review.json：

```sh
python3 scripts/build_board.py review.json --output ui-audit.html --bundle project.ui-audit.json
```

打开 HTML 即可审阅。支持审阅导入的 isdou 主题可以在「UI 资产库 → 审阅」导入便携 JSON。HTML 和 JSON 都内含图片，分享前请检查截图。跨轮复用相同的 boardId、页面 ID 与问题 ID，只补充变化的内容和实拍。

在对话中交付时，可将便携包命名为 `<boardId>.ui-audit.json` 并给出文件链接，便于主题识别审阅卡片。无需将截图编码发送给模型。
