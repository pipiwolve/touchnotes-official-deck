# 官方方案 HTML 设计与素材库

可复用的 16:9 HTML 展示规范、页面模板和按项目批次沉淀的图片资产。

## 获取与协作

```bash
git clone https://github.com/pipiwolve/touchnotes-official-deck.git
cd touchnotes-official-deck
```

- [DESIGN.md](DESIGN.md)：视觉、组件、内容和交付规范。
- [CONTRIBUTING.md](CONTRIBUTING.md)：分支、素材入库、脱敏、授权和容量规则。
- [asset-gallery.html](asset-gallery.html)：首批 Logo、官方素材和本地模拟案例。
- [assets/manifest.json](assets/manifest.json)：全部素材的统一索引。

## 使用页面模板

1. 复制 `starter.html` 修改新方案，公共样式集中在 `tokens.css`。
2. 将已审核素材登记到 `assets/batches/`，再在 HTML 中引用。
3. 打包为单个 HTML：

```bash
python3 -I scripts/package_deck.py starter.html dist/deck.html
```

脚本只依赖 Python 标准库。输出文件已存在时默认停止，确认替换自己生成的旧文件时添加 `--force`。

## 沉淀新一期素材

原始图片先放入本地 `intake/raw/YYYY-MM-project-phase/`，该目录不会提交。完成脱敏与授权检查后登记：

```bash
python3 -I scripts/register_assets.py \
  intake/raw/2026-12-project-phase/example.png \
  --batch 2026-12-project-phase \
  --category mvp \
  --truth mock \
  --privacy not-applicable \
  --rights internal \
  --source "项目 POC 本地模拟" \
  --alt "业务案例模拟页面" \
  --api "multimodal" \
  --tags "案例01,桌面"
```

真实用户图片的登记要求见 [CONTRIBUTING.md](CONTRIBUTING.md)。每次提交前运行：

```bash
python3 -I scripts/validate_assets.py
```

## 当前收录

- `assets/logos/`：2 份跨期复用的品牌文件。
- `assets/batches/2026-12-touchnotes-agentapi/official/`：4 份方案内官方素材和 3 份原始 PNG。
- `assets/batches/2026-12-touchnotes-agentapi/mvp/`：10 份本地模拟素材。
- `assets/batches/2026-12-touchnotes-multimodal/product/`：1 份已检查的智能文档解析控制台截图。

共 20 份独立图片。当前没有真实用户输入图或多模态 API 原始请求、响应截图。后续取得并完成脱敏、授权审核后，按新批次登记，不把模拟素材改标为真实案例。

## 页面操作

方向键、PageUp、PageDown、空格翻页，Home 返回首页，End 跳转末页。浏览器地址使用 `#1` 至 `#7` 定位模板页面。

使用 Chrome 打印 PDF 时开启背景图形、关闭页眉页脚、边距设为 0。完整命令和验收标准见 [DESIGN.md](DESIGN.md)。

收录素材不代表获得新的商标或转载授权。对外使用前检查品牌规范与授权范围。
