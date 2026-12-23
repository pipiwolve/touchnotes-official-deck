# 官方方案 HTML 设计库

从 `touchnotes-agentapi-final-20261222.html` 提取的可复用设计规范、页面模板和素材库。

## 获取与协作

```bash
git clone https://github.com/pipiwolve/touchnotes-official-deck.git
cd touchnotes-official-deck
```

其他项目可以复制整个目录后修改 `starter.html`，也可以通过 Git 分支协作更新公共规范与组件。提交前运行打包脚本，并确认 `DESIGN.md` 的验收清单。

## 从这里开始

1. 阅读 [DESIGN.md](DESIGN.md)，确认视觉、内容和交付规则。
2. 打开 [asset-gallery.html](asset-gallery.html)，查看 Logo、官方素材与本地模拟素材。
3. 复制 [starter.html](starter.html) 修改新方案，公共样式集中在 `tokens.css`。
4. 打包为单个 HTML：

```bash
python3 -I scripts/package_deck.py starter.html dist/deck.html
```

脚本只依赖 Python 标准库。输出文件已存在时默认停止，确认替换自己生成的旧文件时添加 `--force`。

## 页面操作

- 方向键、PageUp、PageDown、空格翻页。
- Home 返回首页，End 跳转末页。
- 浏览器地址使用 `#1` 至 `#7` 定位模板页面。

## 导出 PDF

使用 Chrome 打印，背景图形保持开启，页眉页脚关闭，边距为 0。打印规则已经写入 `tokens.css`。完整命令和验收标准见 [DESIGN.md](DESIGN.md)。

## 素材边界

`assets/official/` 是官方素材，`assets/mvp/` 是本地模拟素材，`assets/logos/` 是原始 Logo 文件。素材来源、尺寸和 SHA-256 记录在 `assets/manifest.json`。

收录素材不代表获得新的商标或转载授权。对外使用前检查品牌规范与授权范围。模板中的模拟产品页不能改标为线上实测。
