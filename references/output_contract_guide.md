# output_contract 与 result.json 指南

`result.json` 的评分是硬性检查：缺少 `case_id` 或 output_contract 的必填字段会直接失分。按下面顺序执行。

## 1. 定位契约

在 `/input/case.json` 中定位（字段名可能不同，都要识别）：

- `output_contract` / `outputContract` / `result_schema` / `outputs` / `expected_artifacts`

契约可能是三种形态之一：

1. **对象 schema**：键为字段名，值为类型或嵌套 schema；必填字段标记为 `required: true`，或用 `required` / `requiredFields` 列表列出。
2. **字段名列表**：`["case_id", "figures", "asset_mapping", ...]`，列表里每个字符串都是必填字段名。
3. **文字描述**：一段话描述 result.json 应包含哪些字段（无结构化 schema）。

## 2. 提取必填字段

- 对象 schema：遍历找出所有 `required: true` 的键，以及 `required`/`requiredFields` 列表中的字段名。
- 字段名列表：每个字符串都视为必填字段名。
- 文字描述：从描述中摘出字段名逐项补齐；不确定时保守地多给字段，并在 `notes` 说明来源。
- 同时记录每个字段的**类型要求**（string / list / object / number / bool）与含义。

## 3. 组装 result.json

- 顶层必须含 `case_id`，取 case.json 的 `case_id` / `caseId` / `id`。
- 契约的每个必填字段逐一填入，键名与类型逐字照用；不要自行改名（如把 `figures` 写成 `figs`）。
- 路径字段写相对 `/app/output` 的真实相对路径（如 `figures/figure_01.svg`）；内容字段写真实内容，不放占位符。
- 图稿列表可能在嵌套字段里（如 `outputs.figures`）：把每张图的 svg/png/路径字段都填真实路径，不遗漏。
- 保留项回写：加 `preserved` 数组（`text` 原文 + `status`），并把对象/素材/数量核对结论写进 `notes`。
- 契约未定义结构时，用 `templates/result.template.json` 的缺省结构。

## 4. 校验

```bash
python3 -m json.tool /app/output/result.json > /dev/null && echo OK
python3 <SKILL_DIR>/scripts/check.py --output /app/output --input /input/case.json
```

check.py 会做：

- result.json 合法性与 `case_id`；
- 契约三种形态的必填字段（含 `outputs`/`expected_artifacts` 键名变体）；
- 递归查找图稿列表，逐一校验 svg/png/路径字段对应的文件存在；
- `preserve` 列表中的每个字符串在输出 SVG 文本中逐字出现（存在性 + 缺失报告）；
- 配置/映射文件存在。

## 5. 常见失分点

- 漏掉 `case_id`。
- 字段名与契约不一致（大小写、单复数）。
- 路径指向不存在的文件。
- 用文字描述代替真实文件路径（契约要求文件时）。
- result.json 写成建议而非“实际生成结果”。
- 配置格式与契约要求不符（契约要 JSON 却只给 YAML）。
