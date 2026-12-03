# 看板输入与更新

在当前项目的审阅目录中维护一份 UTF-8 JSON。图片路径相对于这个 JSON 文件解析。生成器会嵌入本地截图，生成一个可离线打开的 HTML 文件。

```json
{
  "title": "订单工作台 · UI 审阅",
  "boardId": "orders-desktop-review",
  "baseline": "验收环境，采购员，1440 × 900",
  "pages": [
    {
      "id": "order-list",
      "title": "订单列表",
      "group": "采购",
      "viewport": {"width": 1440, "height": 900},
      "before": "captures/order-list-before.jpg",
      "proposal": "captures/order-list-proposal.png",
      "issues": [
        {
          "id": "01",
          "title": "筛选范围被截断",
          "detail": "在默认宽度下看不到当前选择的日期范围。",
          "proposal": "调整日期控件宽度，保留筛选逻辑。",
          "status": "open",
          "x": 0.71,
          "y": 0.29
        }
      ]
    }
  ]
}
```

- `boardId`、页面 ID 和页内问题 ID 均使用字母、数字、下划线或横线。同一看板迭代时沿用已有 ID，新的项目或独立审阅使用不同看板 ID。
- `before` 是实际基线截图。可选的 `proposal` 是设计效果图，`after` 是实际运行后截图。支持 PNG、JPEG 和 WebP。可选的 `designUrl` 指向该页面对应的设计稿。页面没有标记问题也可使用 `"issues": []`。
- `x`、`y` 相对于**整张截图**的左上角，范围为 0 到 1。给有确切位置的问题加标记时成对填写。修后位置不同，可给 `afterX` 和 `afterY`，以修后截图为准。
- 状态可用 `open`（待处理）、`fixed`（已修）、`keep`（保留现状）、`verify`（待复核）。`fixed` 要有同页 `after` 图和说明实际改动的 `result`。更新后同页可以同时保留基线、提案与修后图。
- 登录后截图和业务资料只放在用户授权的位置。HTML 内含图片，分享 HTML 也会分享截图内容。

```bash
python3 ~/.codex/skills/ui-audit-board/scripts/build_board.py path/to/review.json --output path/to/ui-audit.html
```

反馈 JSON 的 `boardId` 标识看板，每条 `entries` 记录 `pageId`、`issueId`、`decision` 和 `note`。用 `apply` 执行提案，`keep` 保留现状，`revise` 结合备注处理。只写备注时，`decision` 为 `null`。浏览器本地存储可能受文件 URL 或隐私设置影响。跨设备、移动文件或覆盖生成前先导出反馈。

同页可以添加 `"reference":{"image":"captures/reference.png","label":"T3 Code 设置","url":"https://example.com/design"}`。生成时附加 `--bundle project.ui-audit.json`，即可输出包含参考来源、截图和问题的便携数据。资产库的修后验收需要为具体问题附上实际运行截图。已有审阅下次优先加载原看板和反馈，仅补拍发生变化的界面。
