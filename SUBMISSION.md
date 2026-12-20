# SUBMISSION — 系列图的素材与风格统一（figure-series-unify）

## 好任务

本 Skill 面向“系列图的素材与风格统一”中的核心子任务：一套科研插图中多张图稿，同类对象画法不统一、配色与字体不一致、素材未复用，且新增或替换一张图稿时需反复重调视觉细节。典型输入为 `case.json` + `task.md` 组织的一组已有或待增补/替换的图稿、对象说明、可用素材（现成文件或描述）与参考样式要求；期望产出为每张图的可编辑 SVG + PNG 预览、可复用的素材—图稿映射与样式配置，以及满足案例 `output_contract` 的 `result.json`。

明确不处理：自行创造科学内容或凭空补数据/标注；单张孤立插图的纯美化；以“顶刊风格/去 AI 味”为唯一目标的重绘。

这个任务值得做，因为系列一致性是论文与汇报配图中反复出现、耗时且易出错的问题：多图之间的对象画法、图标、配色、字体只要有一处漂移，整套图就显失专业；而“新增一张图就要重新对齐全部视觉细节”是典型的高成本返工。把“用哪些素材、怎么统一、如何复用到新图”固化为可执行规则，能同时降低返工与漂移风险。

## 好作品

入口 `SKILL.md` 携带有效的 `name`/`description` YAML frontmatter，定义六步工作流与判定规则；其余文件按职责分工：

- `SKILL.md`：流程与决策规则（盘点两张表 → 单一事实源 → 共享素材库 → 逐图生成 → 自检 → result.json），含字段语义表（对象/素材/**对象—素材绑定**/样式/保留/契约）、缺省样式令牌、冻结提示词、预算分配、质量清单与失败处理。
- `templates/figure_template.svg`：每张图复制的 SVG 骨架，固定 `<style>`、箭头 `<marker>` 与一个最小完整示例；颜色/字号/线宽标注对应 `style_config` 令牌，字体含 CJK 回退，`<use>` 兼容 `xlink:href`。
- `templates/style_config.template.yaml` / `asset_mapping.template.yaml`：可复用的样式配置（含基准画布与缩放）与素材—图稿映射（含来源、出现图、每图数量）。
- `templates/result.template.json`：result.json 缺省结构（含保留项回写）。
- `references/`：风格统一、内容/数量/版式保留、交付契约三份细则。
- `scripts/check.py`：只读自检脚本（Python 3 标准库），校验契约必填字段、递归图稿路径、保留项原文存在性、对象标签覆盖、配置存在性。

关键设计是把“一致性”落到机制而非口头要求：所有图引用同一份样式块与同一组 `<symbol>` 素材符号（定义一次、多处 `<use>`）；样式配置与模板的每个颜色/字号/线宽一一对应；生图模型的提示词按固定顺序拼装且只允许“本图内容”变化。新增/替换图稿时只追加素材符号或映射条目，不修改既有规则，从而保证系列可扩展而不破坏一致性。对契约采取“字段名自适应 + 以 `output_contract` 为准”的策略，降低隐藏案例 schema 变化带来的失分风险。

## 好效果

以下为实际做过并复核的验证，不使用任何基准分数或未执行的检查：

1. **自检脚本正/反向验证**：`scripts/check.py` 覆盖契约三种形态（对象 schema、字段名列表、文字描述提示）与键名变体（`output_contract`/`outputContract`/`result_schema`/`outputs`/`expected_artifacts`）。在合成案例上验证：合法产物 PASS；缺失 `case_id`、缺失图稿文件、契约必填字段缺失、保留项未出现在 SVG 时均正确 FAIL；嵌套图稿字段与字段名列表契约正确识别。
2. **保留项逐字校验**：`preserve` 列表中的字符串按 Unicode NFKC 归一化后（如 `CO₂` 匹配 `CO`+下标 `2`）在生成 SVG 文本中逐字查找，并正确处理 `&lt;` 等转义实体；且只在 SVG 图稿中校验、不以 result.json 中的自我声明代替证据。
3. **风格统一机制验证**：两张演示 SVG 共享逐字节一致的 `<defs>` 块（样式 + 箭头 + 素材符号），仅正文不同；模板中全部 5 个十六进制色均映射到 `style_config` 的对应令牌，CJK 字体回退与 `xlink:href` 兼容已写入模板。
4. **包约束核验**：共 12 个文本文件、总计约 47 KB，扩展名均在允许清单（.md/.txt/.py/.yaml/.svg/.json），无 pdf/docx/pptx/png 等违禁类型、无符号链接、无账号/口令/令牌/API Key；`SKILL.md` frontmatter 可被 YAML 解析，`result.template.json` 为合法 JSON，`figure_template.svg` 良构。

限制与失败点：平台公开测试数据（case-0101~0104，wenyon 数据集 `paper2arm-task-challenge-c6011c12-86d907f2@1`）在本机无法拉取——`bohr wenyon` 需要平台注入的 Vouch 凭证，本地托管会话未提供，因此未在真实隐藏案例上运行，也不声称任何基准得分。为此 SKILL 设计为对 case.json 字段名自适应，并始终以 `output_contract` 为准组装 result.json。
