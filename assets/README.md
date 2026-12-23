# 素材索引与目录规则

`manifest.json` 是全部图片的统一索引，记录文件路径、批次、分类、尺寸、SHA-256、来源、替代文本、真实性、隐私检查和授权状态。

```text
assets/
├── manifest.json
├── logos/                         # 跨期复用的品牌原始文件
└── batches/
    └── YYYY-MM-project-phase/     # 每期业务素材
        ├── official/
        ├── product/
        ├── cases/
        ├── user-input/
        ├── api-evidence/
        ├── mvp/
        └── README.md
```

首批 `2026-12-touchnotes-agentapi` 含 7 份官方素材和 10 份本地模拟素材，两个 Logo 放在共享目录。`2026-12-touchnotes-multimodal` 另含 1 份已检查的智能文档解析控制台截图。当前共 20 份图片，没有真实用户输入图或多模态 API 请求、响应截图。

新增素材使用 `../scripts/register_assets.py`，不要手工复制后直接提交。完全相同的图片只保留一份，变化版本新建批次或文件，禁止覆盖旧图。原始未审核文件放在 `../intake/raw/`，不会进入 Git。

收录素材不构成商标、版权或对外转载授权。真实用户图片必须先脱敏并确认授权。源稿没有享做笔记 Logo，本库不补画或推定其品牌文件。
