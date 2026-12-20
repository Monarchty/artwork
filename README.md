# figure-series-unify — 使用说明

统一一组科研插图的素材复用与视觉风格，同时保留每张图的科学内容、版式方向与对象数量。

## 入口与文件分工

| 文件 | 作用 |
| --- | --- |
| `SKILL.md` | 入口（含 name/description frontmatter）。定义六步工作流、字段语义表、默认样式令牌、冻结提示词、预算分配、自检与限制。 |
| `templates/figure_template.svg` | 每张图复制的 SVG 骨架：共享 `<style>`、箭头 `<marker>`、素材符号占位与一个最小完整示例；颜色/字号/线宽标注对应 style_config 令牌。 |
| `templates/style_config.template.yaml` | 样式配置模板（配色/字体/线宽/箭头/图标/版式 + 基准画布与缩放）。 |
| `templates/asset_mapping.template.yaml` | 素材 → 对象 → 图稿映射模板（含来源、出现图、每图数量）。 |
| `templates/result.template.json` | result.json 缺省结构（含保留项回写）。 |
| `references/style_rules.md` | 风格统一细则（令牌↔模板对应、参考图抽取、画布缩放、字体）。 |
| `references/preservation_rules.md` | 内容/数量/版式保留细则（文字 diff、转义与上下标、位图识读）。 |
| `references/output_contract_guide.md` | result.json 与 output_contract 操作指南（三种契约形态 + 键名变体）。 |
| `scripts/check.py` | 只读自检脚本（Python 3 标准库）：契约必填字段、递归图稿路径、保留项原文存在性、配置存在性。 |

## 调用方式

运行时 Skill 挂载于 `/skills/weekly-skill`（提交入口 `/app/submission/SKILL.md`），输入在 `/input/case.json`（及 `task.md`），工作目录 `/app/work`，产物写入 `/app/output`。包内相对路径（`templates/`、`references/`、`scripts/`）都以 SKILL.md 所在目录为基准解析。Agent 依 SKILL.md 六步执行即可，无需预处理。

## 输入 / 输出

- **输入**：一组已有或待增补/替换的图稿、对象说明、可用素材（现成文件或描述）、参考图或样式要求；由 case.json 与 task.md 组织。
- **输出**：每图可编辑 SVG + PNG 预览；可复用的素材—图稿映射与样式配置（YAML 或 JSON，以契约为准）；满足案例 output_contract 的 `result.json`（含 case_id、保留项回写）。

## 适用限制

- 不做科学内容创作，不补全输入缺失的数据或标注。
- 案例字段名或语义缺失时按原文保留，不主观推断。
- 生图模型仅用于 PNG 预览；内容与样式的权威是 SVG。
- 提交包仅文本文件（不含图片/PDF 等二进制）；运行时生成的图稿不受此限制。
