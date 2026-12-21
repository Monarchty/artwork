# output_contract 与 result.json 指南

result.json 的契约是硬性检查：缺 `case_id` 或契约必填字段会直接失分。

## 1. 定位契约

在 `/input/case.json` 中定位（键名可能不同，都识别）：`output_contract` / `outputContract` / `result_schema` / `outputs` / `expected_artifacts`。

契约三种形态：

1. **对象 schema**：键为字段名；必填用 `required: true` 标记，或用 `required`/`requiredFields` 列表。
2. **字段名列表**：`["case_id","figures","asset_mapping",...]`，每个字符串都是必填字段名。
3. **文字描述**：一段话说明应包含哪些字段。

## 2. 提取必填字段

- 对象 schema：找出所有 `required:true` 键 + `required`/`requiredFields` 列表。
- 字段名列表：每个字符串都必填。
- 文字描述：摘出字段名逐项补齐；不确定时保守多给字段，`notes` 说明来源。
- 记录每个字段的类型（string/list/object/number/bool）。

## 3. 组装 result.json

- 顶层必须含 `case_id`（取 `case_id`/`caseId`/`id`）。
- 契约每个必填字段逐字填入，键名与类型照用，不自作主张改名。
- 路径字段写相对 `/app/output` 的真实路径（如 `figures/fig1.svg`）；内容字段写真实内容，不放占位符。
- render.py 已生成 `case_id`、`figures`（含每图 svg/png/nodes/labels）、`asset_mapping`、`style_config`、`status`、`notes`；缺契约字段时在步骤 5 补齐。
- 契约未定义结构时，用 `templates/result.template.json` 结构。

## 4. 校验

```bash
python3 -m json.tool /app/output/result.json > /dev/null && echo OK
python3 <SKILL_DIR>/scripts/check.py --output /app/output --input /input/case.json
```

check.py 检查：result.json 合法性与 `case_id`；契约必填字段（三种形态 + `outputs`/`expected_artifacts` 变体）；递归找图稿列表并逐一校验 svg/path 文件存在（png 缺失仅提示）；`preserve` 字符串在 SVG 文本逐字出现；配置/映射文件存在。

## 5. 常见失分点

- 漏 `case_id`。
- 字段名与契约不一致（大小写、单复数）。
- 路径指向不存在的文件。
- 契约要求文件却写成文字描述。
- result.json 写成「建议」而非「实际生成结果」。
