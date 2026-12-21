# figure-series-unify — 使用说明

统一一组科研插图的素材复用与视觉风格，同时逐字保留每张图的科学内容、版式方向与对象数量。

## 入口与文件分工

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 入口（含 name/description frontmatter）。五步流程、归一化 spec 格式、默认样式令牌、兜底路径、限制与预算。 |
| `scripts/render.py` | 确定性 SVG 渲染器：读 spec → 生成共享样式/素材符号 + 每图 SVG + `style_config.yaml` + `asset_mapping.yaml` + `result.json` 骨架。 |
| `scripts/check.py` | 只读自检脚本：契约必填字段、递归图稿路径、保留项原文存在性、配置存在性。 |
| `templates/spec.template.json` | 归一化 spec 起手模板。 |
| `templates/figure_template.svg` | 手写兜底 SVG 骨架（共享 `<style>` + `<marker>` + 最小示例）。 |
| `templates/style_config.template.yaml` / `asset_mapping.template.yaml` / `result.template.json` | 与 render.py 输出一致的配置/映射/结果结构模板。 |
| `references/` | 风格统一、内容保留、交付契约三份细则。 |

## 调用方式

运行时 Skill 挂载于 `/skills/weekly-skill`（提交入口 `/app/submission/SKILL.md`），输入在 `/input/case.json`（及 `task.md`），工作目录 `/app/work`，产物写入 `/app/output`。主路径：

```bash
python3 <SKILL_DIR>/scripts/render.py \
  --spec /app/work/spec.json --case /input/case.json --output /app/output
```

## 输入 / 输出

- **输入**：一组已有或待增补/替换的图稿、对象说明、可用素材（现成文件或描述）、参考图或样式要求；由 case.json 与 task.md 组织。
- **输出**：每图可编辑 SVG（+ 可选 PNG 预览）；可复用的素材映射与样式配置；满足案例 output_contract 的 `result.json`（含 `case_id`）。

## 适用限制

- 不做科学内容创作，不补全输入缺失的数据或标注。
- 案例字段名或语义缺失时按原文保留，不主观推断。
- 生图模型仅用于 PNG 预览；内容与样式的权威是 SVG。
- 提交包仅文本文件（不含图片/PDF 等二进制）；运行时生成的图稿不受此限制。
