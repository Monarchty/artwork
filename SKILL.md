---
name: figure-series-unify
description: 统一一组科研插图的素材复用与视觉风格（对象画法、图标、配色、字体一致），同时逐字保留每张图的科学内容、版式方向与对象/节点数量，产出可复用的素材—图稿映射与样式配置，以及满足案例 output_contract 的 result.json。当任务提供多张已有或待增补/替换的图稿、对象说明、可用素材（现成文件或描述）与参考样式要求时使用。
---

# 系列科研图的素材复用与风格统一

本 Skill 的安装目录记为 `<SKILL_DIR>`（运行时通常挂载在 `/skills/weekly-skill`；提交入口为 `/app/submission/SKILL.md`）。`<SKILL_DIR>` 下随包携带 `templates/`、`references/`、`scripts/`。所有包内相对路径都以「SKILL.md 所在目录」为基准解析；若部署同时存在 `/app/submission/` 与 `/skills/weekly-skill/` 两个位置，优先用实际挂载的 `<SKILL_DIR>`（即能找到 `templates/` 的那一个）。工作目录 `/app/work`，最终产物写 `/app/output`。

## 0. 任务定位

处理“一套科研插图中多张图风格不一致、同类对象画法/配色/字体不统一、素材未复用、新增或替换一张图就要重调视觉细节”的问题。把“画什么、用什么素材、怎么统一”变成可重复执行的步骤，并保证新增或替换图稿时沿用同一套已确认的素材与样式规则。

- **适用**：已有/待增补/替换的多张科研插图；案例给出了各对象的科学含义、需使用的素材、参考视觉要求。
- **不处理**：自行创造科学内容或凭空补充数据/标注；单张孤立插图的纯美化；以“顶刊风格”或“去 AI 味”为唯一目标的重绘。
- **核心原则**：内容与版式以输入为准，视觉以一套“冻结的样式表 + 素材库”为准；**SVG 是内容与样式的唯一事实源**，生图模型只用于生成 PNG 预览。

## 1. 输入与必读

生成任何文件前，先完整读取：

1. `/input/case.json` —— 案例主数据（图稿、对象、素材、样式、output_contract）。
2. `/input/task.md` —— 任务书（若存在）。
3. `/input/` 下所有被引用的文件（素材清单、现成素材文件、参考图等；递归读取整个 `/input`，含子目录）。

case.json 的字段名随案例变化，**不要假设固定键名**，按语义定位：

| 语义 | 可能的键名 |
| --- | --- |
| 图稿 | `figures` / `figs` / `图稿` / `stages` / `items` / `panels` |
| 对象 | `objects` / `对象` / `nodes` / `elements` / `entities` |
| 素材 | `assets` / `素材` / `materials` / `resources` / `icons` |
| **对象—素材绑定** | `assignment` / `binding` / `prescribed` / `asset_map` / `mapping` / `object_asset` / `指定素材` |
| 样式 | `style` / `样式` / `style_rules` / `palette` / `fonts` / `theme` |
| 参考图 | `reference` / `references` / `参考` / `ref_image`（及指向的路径） |
| 保留要求 | `preserve` / `keep` / `保留` / `required_content` |
| 交付契约 | `output_contract` / `outputContract` / `result_schema` / `outputs` / `expected_artifacts` |
| 案例 ID | `case_id` / `caseId` / `id` |

要点：

- **绑定关系优先读取**：若案例有 `assignment`/`binding`/`asset_map`/`mapping` 等键，其中“某对象必须用某素材”的绑定是硬约束，必须先解析成映射表，后续不得违背。
- **区分素材来源**：素材可能是①现成文件（路径指向 svg/png/图标）或②文字描述（无文件）。现成文件要**直接复用并登记来源路径**；文字描述才需要新建符号。
- **位图输入**：若已有图稿是位图（png/jpg），先识读再重绘——读出对象、文字、数量、版式方向与相对位置（见步骤 1 的位图前置）；识读不确定处记入 notes，不臆测。
- 某类信息缺失时，先从 task.md 与案例文本补齐；仍缺失才用第 3 节默认规则，并在 result.json 的 `status`/`notes` 中如实说明。

## 2. 工作流程（按序执行）

### 步骤 1 · 盘点与归一化（只读，不生成）

对每张图产出**两张表**，作为后续生成与自检的凭证：

**表 A · 对象—素材—数量核对表**（对应评分维度 D1）。逐图列出：`figure_id`、每个对象的类型、数量、所属素材（绑定关系）、素材来源（现成文件路径 / 描述）。这是逐项勾销的依据，生成后必须逐行复核。

**表 B · 文字逐字清单**（对应评分维度 D3）。逐图列出全部文字：标签、轴名、单位、图例、注释、连线说明、标题、数值，**逐字记录，不改写、不翻译、不“订正”**，并标注特殊字符（希腊字母、上下标、`±`、箭头、下标单位等）的原始形式。同时单列“必须保留项”（来自 `preserve`/`keep`/`required_content`）。

另记录：每图版式方向（横向/纵向/自上而下/自下而上/放射/自由）与整体坐标方向、对象间关系（连线/箭头/包含）及其方向、对象相对位置。

**位图前置**：当输入图稿是位图时，先逐图识读并记录：①全部可见文字（原文）；②对象类型与数量；③版式方向与相对布局；④哪些部分是“必须保留”的。识读不确定的项标记为「不确定」，进入 notes，重绘时保留原文、不臆测。

### 步骤 2 · 建立单一事实源（样式配置 + 素材映射）

只写一次，后续所有图都引用它，禁止每张图重新推导：

1. 样式配置（`style_config`，**YAML 或 JSON，格式以 output_contract 为准**，无约定时用 YAML）。
2. 素材映射（`asset_mapping`，同上）。两者构成“可复用配置”。

样式配置至少包含：配色表（色名 → HEX，含对象类别→颜色映射、节点浅底色、边色、文字色、标题色、图例色）、字体族与字号分级（含 CJK 回退）、线宽/端点/拐角、箭头样式、图标风格、背景、留白与对齐、**基准画布宽高**与缩放基准。**案例给出的样式规则是权威**，缺失项才用第 3 节默认值；默认值不得覆盖案例规定。

**令牌 ↔ 模板一一对应**：`templates/figure_template.svg` 里用到的每个颜色/字号/线宽，都必须能回溯到本配置的某个令牌（模板中以注释标注令牌名）。案例改某色时，同时改配置与模板，两处不得漂移。

**参考样式图 → 令牌**：若案例给出参考样式图（非内容图），先识读并**抽取**其配色、画法、图标风格、字号分级、线宽，冻结进本配置；参考图只作外观依据，不逐图重述。

### 步骤 3 · 建立共享素材库（SVG `<defs>/<symbol>`）

按素材来源分两条路径：

- **现成素材文件**：直接导入/复用原文件，在 `asset_mapping` 登记 `source` 为原路径，不重画。若需在 SVG 中引用，用 `<image>`/`<use>` 指向原文件，或把原文件的图形内容原样内嵌为 `<symbol>`（不改变其外观）。
- **无现成文件（仅描述）**：新建语义化 `<symbol id="asset-…">`，**定义一次、多处 `<use>`**。同一对象类型在所有图中只用同一个 id，禁止逐图重画。

素材符号放入 `/app/output/assets/`（`assets.svg` 或每素材一个文件），并在 `asset_mapping` 登记 `id`、`object_type`、`source`、`appearance`、`used_in`、`count_per_figure`。

### 步骤 4 · 逐图生成（先 SVG，后 PNG 预览）

对每张图：

1. 以 `<SKILL_DIR>/templates/figure_template.svg` 为骨架，复用步骤 2 的样式块与步骤 3 的素材符号。
2. 填入该图内容：对象 `<use>`/形状、连线、文字。**文字逐字复制**自表 B；对象数量、版式方向、相对位置与输入一致。
3. **SVG 文本转义**：`&` → `&amp;`、`<` → `&lt;`、`>` → `&gt;`、`"`（属性中）→ `&quot;`；上下标用 `<tspan baseline-shift>`（上标 `super`、下标 `sub`）或 `<tspan dy>`，希腊字母/±/箭头等按原文保留（可用 Unicode 或 `&#x…;` 实体）。
4. 输出可编辑 SVG 到 `/app/output/figures/<id>.svg`。命名以 output_contract 为准；缺省用 case 中的图 id；再缺省 `figure_01.svg` 等。
5. 生成 PNG 预览到 `/app/output/figures/<id>.png`：
   - 优先：环境若含 `rsvg-convert` / `cairosvg` / `inkscape` 等光栅化工具，用它把 SVG 转 PNG（最一致）。
   - 否则：调用生图模型生成 PNG，提示词按第 4 节“冻结提示词模板”拼装，把该 SVG（或参考图）作为参考图传入（若工具支持）。PNG 仅作预览，内容与样式以 SVG 为准；失败时降级为“仅交付 SVG”，并在 result.json 标注。

### 步骤 5 · 自检

若 Python 可用，运行 `python3 <SKILL_DIR>/scripts/check.py --output /app/output`（可加 `--input /input/case.json`）。随后按第 6 节清单逐项人工核对。

### 步骤 6 · 写 result.json

按第 5 节写出 `/app/output/result.json`，并把“保留项落实情况”回写进去（见第 5 节第 6 条）。

### 复用到新案例 / 新增替换图稿

新增或替换一张图时：不改 `style_config` 与 `asset_mapping` 中的既有规则；只在该图内 `<use>` 既有素材符号；若出现新对象，才新增素材符号并追加到映射，其余图不动。

## 3. 默认样式令牌（仅当案例未指定时）

- 配色（色名 → HEX，全部令牌须与模板一致）：`primary #2C5F8A`、`secondary #5AA469`、`accent #D98324`、`warning #C0392B`、`neutral #6B7280`、`background #FFFFFF`、`stroke #1F2937`、`node_fill #EAF1F8`（节点浅底色）、`text_primary #1F2937`、`title #111827`、`legend #374151`、`edge #6B7280`。
- 字体：标签/正文 `Arial, "Helvetica Neue", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif`；数值/等宽 `"DejaVu Sans Mono", monospace`。
- 字号（按基准画布 1000 宽）：标题 28、节点标签 20、图例/注释 16、轴刻度 14。
- 线宽：主边 2、次边 1.5、描边 1.5；圆角 6；箭头用 `<marker>` 定义一次（实心三角形，边长约 8）。
- 图标：扁平、单色填充或浅色填充加深色描边；不叠加阴影、渐变、装饰纹理。
- **缩放规则**：画布宽不等于基准 1000 时，字号与线宽按 `实际宽度 / 基准宽度` 等比例换算，保持视觉等效（高度变化不影响字号/线宽）。

## 4. 冻结提示词模板（生图模型 PNG 预览用）

每次调用生图模型按固定顺序拼装，只改“本图内容”部分：

```
STYLE:  <样式摘要：配色、字体、线宽、图标风格、版式；逐次固定不变>
ASSETS: <本图涉及对象的素材画法摘要，逐字复用 asset_mapping 中的定义>
CONTENT:<本图内容：对象、数量、位置、连线方向；所有文字逐字给出>
LAYOUT: <版式方向与相对布局，与 SVG 一致>
TEXT:   图中所有文字必须逐字呈现，不得改写、遗漏、增删
```

相邻图之间只允许 CONTENT（与必要的 LAYOUT）变化，STYLE 与 ASSETS 必须逐字一致。生成结果若与 SVG 不符，以 SVG 为准；最多重试 2 次，仍不符则交付 SVG，并在 result.json 标注 PNG 偏差。

**提示词裁剪（预算内）**：STYLE/ASSETS 用紧凑“摘要”（几行），不要全量粘贴配置；配置全文只按需引用，避免撑爆单次响应 16384 tokens。

## 5. result.json 与 output_contract（必读）

1. 从 case.json 定位契约：`output_contract` / `outputContract` / `result_schema` / `outputs` / `expected_artifacts`。
2. `result.json` 必须包含 `case_id`（取 case.json 的 `case_id`/`caseId`/`id`），以及契约声明的**每一个必填字段**，字段名与类型逐字照用，不得改名、不得遗漏。契约可能是对象 schema、字段名字符串列表、或文字描述三种形态，分别处理：
   - 对象 schema：取 `required:true` 的键与 `required`/`requiredFields` 列表中的字段名；
   - 字段名列表：列表里每个字符串都是必填字段名；
   - 文字描述：按描述中的字段名逐项补齐（不确定时保守多给字段并在 notes 说明）。
3. 字段值必须指向真实生成的文件（相对 `/app/output` 的路径）与真实配置内容，不得放占位符。
4. 契约未声明结构时，用缺省结构（见 `templates/result.template.json`）。
5. 写完用 `python3 -m json.tool` 校验为合法 JSON，并确认未写入任何账号、口令、令牌或 API Key。
6. **保留项回写**：在 result.json 中增加 `preserved` 数组（每项：`text` 原文 + `status` `kept/missing/uncertain`），并把对象/素材/数量的核对结论写进 `notes`（或契约允许的字段），保证 D1/D3 逐项可追溯。

## 6. 质量检查清单（交付前逐项核对）

- [ ] 每张图都有 SVG（可编辑）与 PNG 预览，路径已写进 result.json。
- [ ] 所有 SVG 引用同一份样式块与同一组素材符号，配色/字体/线宽/箭头跨图一致；模板每个颜色/字号/线宽都能回溯到 style_config 令牌。
- [ ] 表 A 逐项勾销：每个对象都用**指定素材**、数量与案例一致，无“换成近似物”；现成素材文件被复用并登记来源。
- [ ] 表 B 逐项 diff：每段文字逐字一致；对象数量、版式方向、相对位置与输入一致；`preserve` 保留项逐项可追溯并回写 result.json。
- [ ] `asset_mapping` 与 `style_config` 可复用：新增/替换图稿只需套用，无需改既有规则。
- [ ] result.json 含 `case_id` 与契约全部必填字段，为合法 JSON，无凭据。
- [ ] 请求次数与单次输出在预算内（见第 7 节）。

## 7. 预算与执行上限

平台预算：64 次模型请求、900 秒、单次响应（含推理）≤16384 tokens。建议分配：

- 读输入 + 盘点 + 配置/映射：5~8 次请求（文本，短）。
- 每张图：SVG 写作 1 次（≤16384 tokens）+ PNG 生成 1 次 + 重试 ≤2 次 = ≤4 次请求。
- result.json + 自检 + 修正：3~5 次请求。
- 合计（以 4 张图计）：8 + 16 + 5 ≈ 29 次，留足余量。图数增多时按比例收紧：优先保证“每图 1 次 SVG + 1 次 PNG”，重试只在明显不符时才做。

## 8. 失败与限制（如实处理，不编造）

- 生图模型无法忠实生成 PNG 时，交付 SVG，并在 result.json 的 `status`/`notes` 说明；不得为“好看”篡改 SVG 内容。
- 案例字段缺失或歧义时，保留原内容逐字呈现，不主观补全科学内容。
- 只写实际状态、来源与限制；不声称完成了未执行的检查。
