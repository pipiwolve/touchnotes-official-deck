# 素材库协作与长期维护

## 维护原则

`main` 始终保持可复用状态。每期素材使用短生命周期分支，通过 Pull Request 合并。旧批次不覆盖，修正图片时新增文件并保留来源关系。

```text
main
 ├── assets/2026-12-touchnotes-agentapi       # 已合并，可继续追加同批次说明
 ├── assets/2026-12-touchnotes-multimodal    # 新一期素材
 └── assets/2027-01-next-project-poc         # 下一期素材
```

分支只承担评审流程，长期分类由 `assets/batches/` 目录承担。不为每个项目建立长期分支，避免素材分散在无法同时浏览的分支中。

## 每次入库

1. 从最新 `main` 创建 `assets/YYYY-MM-project-phase` 分支。
2. 将原始文件放入本地 `intake/raw/YYYY-MM-project-phase/`。此目录不会提交。
3. 完成脱敏、真实性与授权检查。
4. 按案例调用登记脚本。不同来源或不同替代文本的图片分开登记。

```bash
python3 -I scripts/register_assets.py \
  "intake/raw/2026-12-touchnotes-multimodal/case-01.png" \
  --batch 2026-12-touchnotes-multimodal \
  --category user-input \
  --truth real-sanitized \
  --privacy reviewed \
  --rights client-authorized \
  --source "享做笔记多模态 POC，客户提供脱敏样例" \
  --alt "复杂手写笔记输入样例，已脱敏" \
  --api "multimodal" \
  --tags "手写,OCR,案例01"
```

本地模拟图使用 `--truth mock --privacy not-applicable --rights internal`。官方公开材料使用 `--truth official --privacy not-applicable --rights official`。真实产品界面使用 `--truth real-sanitized --privacy reviewed`，并按来源选择内部或客户授权。

5. 在对应批次目录补一份 `README.md`，说明业务背景、案例清单、关联 API、素材日期和限制。不要把真实姓名或密钥写入说明。
6. 运行校验和模板打包：

```bash
python3 -I scripts/validate_assets.py
python3 -I scripts/package_deck.py starter.html /tmp/deck-check.html --force
```

7. 提交图片、`assets/manifest.json` 和批次说明，创建 Pull Request。
8. 合并后可打标签，例如 `assets-2026.12.23`，方便项目锁定某次素材快照。

## 分类选择

| 素材 | `category` | `truth` |
|---|---|---|
| 官方文档、认证、控制台 | `official` | `official` |
| 真实产品页面，已脱敏 | `product` | `real-sanitized` |
| 业务输入、处理过程与输出 | `cases` | 按实际性质选择 |
| 用户或客户提供的输入图片 | `user-input` | 按实际性质选择 |
| API 请求、响应与任务状态 | `api-evidence` | 按实际性质选择 |
| 本地模拟、POC 页面 | `mvp` | `mock` |

一张图只选一个主分类，其他检索维度写入 `tags`。输入图与结果截图分别登记，通过相同案例标签关联。

## 保留与去重

- 内容有变化就保留新文件，包括同一页面在不同日期的版本。
- SHA-256 完全相同的图片只存一份，登记脚本记录 `also_used_in`。
- 禁止覆盖已有图片。需要替换时新增文件，在新文档中引用新版本。
- Git 历史用于追踪变化，批次目录用于日常浏览，全局 manifest 用于检索。
- 原始未脱敏文件只留在本地接收区，不进入 Git。

## 容量边界

普通 PNG、JPEG、GIF、WebP 直接进 Git，单文件上限 25 MiB。原图优先 PNG，照片优先 JPEG，不为缩小仓库反复转码。

视频、设计源文件或大量原图超过此边界时，再启用 Git LFS 或受控对象存储。manifest 仍保留尺寸、哈希、来源和存储位置。不要等仓库膨胀后迁移历史。

## 隐私与授权

私有仓库不等于获得对外使用权。真实用户图片必须完成脱敏并记录客户授权，密钥和真实账号信息一律不入库。发现敏感信息已经提交时，立即停止传播并轮换相关凭据，再清理 Git 历史，普通删除提交不能消除泄露。
