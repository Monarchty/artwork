---
name: figure-series-unify
description: 把一套科研插图的素材复用与视觉风格统一起来：同一对象用同一素材图标、同一配色与字体，同时逐字保留每张图的科学内容、版式方向与节点数量，并产出可复用的素材映射与样式配置以及满足 output_contract 的 result.json。当任务提供多张已有或待增补/替换的图稿、对象说明、可用素材与参考样式要求时使用。
---

# 系列科研图的素材复用与风格统一

`<SKILL_DIR>` 是本 Skill 安装目录（运行时通常为 `/skills/weekly-skill`）。包内携带 `scripts/`、`templates/`、`references/`。工作目录 `/app/work`，产物目录 `/app/output`。

## 核心思路（先读）

1. **内容以输入为准，视觉以一套冻结样式 + 共享素材符号库为准。**
2. **风格一致与内容逐字保留不靠模型手写 SVG**，而靠 `scripts/render.py` 确定性渲染：同一套样式、同一组素材符号，文字逐字转义。模型只做它擅长的一步——**把 case 输入翻译成归一化 spec**。
3. **SVG 是内容与样式的唯一事实源**；生图模型只用于生成 PNG 预览，PNG 与 SVG 不一致时以 SVG 为准。

## 输入

先完整读取 `/input/case.json`、`/input/task.md`，以及 `/input/` 下所有被引用的文件（素材文件、参考图等，含子目录）。

case.json 的字段名可能不固定，按语义定位（不要死记键名）：

- 图稿：`figures` / `figs` / `stages` / `items` / `panels` / `图稿`
- 对象/节点：`objects` / `nodes` / `elements` / `entities` / `对象`
- 素材：`assets` / `materials` / `resources` / `icons` / `素材`
- 对象—素材绑定：`assignment` / `binding` / `mapping` / `asset_map` / `prescribed` / `object_asset`
- 样式：`style` / `style_rules` / `palette` / `theme` / `样式`
- 保留要求：`preserve` / `keep` / `required_content` / `保留`
- 交付契约：`output_contract` / `outputContract` / `result_schema` / `outputs` / `expected_artifacts`
- 案例 ID：`case_id` / `caseId` / `id`

**对象→素材的绑定是硬约束**：某对象被指定用某素材时，必须照用，不得换成近似物。素材可能是①现成文件（路径）或②文字描述（无文件）；现成文件要复用并登记来源。

**参考样式（图或规则）优先读取**：若案例给出参考样式图（非内容图），先识读其配色、字体、线宽、图标风格与节点画法，抽取成 style 令牌写进 spec 的 `style` 字段（如 `{"primary":"#…","node_shape":"…"}`），再跑 render.py；参考图只作外观依据，不逐图临摹。案例给的是明确样式规则时，同样冻结进 `style`。

## 工作流程（按序执行）

### 步骤 1 · 盘点（只读，不生成）

对每张图记录：图 id/标题、版式方向（横向/纵向/自上而下/放射/网格/自由）、对象列表（类型 + 数量 + 全部文字）、连线关系与方向、必须保留项（来自 `preserve`/`keep` 等）。**所有文字逐字记录：不改写、不翻译、不"订正"、不增减**，保留希腊字母、上下标、`±`、箭头、下标单位等的原形。

### 步骤 2 · （可选）写归一化 spec

case.json 结构清晰时**可跳过本步**，直接进步骤 3（render.py `--case` 自动抽取）。只有需要归一化/修正时才写 `/app/work/spec.json`（格式见下）：覆盖自动抽取不准的图稿/对象/素材/样式，或显式列出 figures/nodes/edges。

### 步骤 3 · 确定性渲染

最简单（优先）——直接让 render.py 从 case.json 自动抽取，`--spec` 可省略：

```
python3 <SKILL_DIR>/scripts/render.py --case /input/case.json --output /app/output
```

如需归一化/修正（自动抽取有误、字段名特殊、要覆盖样式），再写 `/app/work/spec.json` 并加上 `--spec`：

```
python3 <SKILL_DIR>/scripts/render.py --spec /app/work/spec.json \
  --case /input/case.json --output /app/output
```

生成：`/app/output/figures/*.svg`、`/app/output/style_config.yaml`、`/app/output/asset_mapping.yaml`、`/app/output/result.json`（含 case_id、figures、assets、mapping、style、preserved、counts 等，覆盖契约字段）。若环境有 `cairosvg`，会顺带生成 PNG。render.py 保证：共享样式与素材符号、XML 转义、`count>1` 数量角标、`lr/tb/left-right/top-bottom/grid/自由坐标` 版式、位图素材复制到 `assets/` 并以 `<image>` 复用。

渲染后**检查输出**：图数、每图节点数、文字是否与输入一致；不一致就写 spec 覆盖后重跑。

### 步骤 4 · PNG 预览（仅当案例/契约要求 PNG 时）

- 若 render.py 已生成 PNG，直接用。
- 否则调用生图模型：把对应 SVG（或其内容摘要）作为参考图传入，提示词里**逐字给出全部文字**，要求与 SVG 一致。最多重试 2 次，仍不符则以 SVG 为准，并在 result.json 注明 PNG 偏差。

### 步骤 5 · 定稿 result.json + 自检

按 `output_contract` 补齐 result.json 的**每一个必填字段**（字段名与类型照用，不得改名遗漏）；确认含 `case_id`，且 figure/config 路径真实存在；确认未写入任何账号、密码、令牌或 API Key。最后用 `python3 -m json.tool` 校验 JSON 合法；可选运行 `python3 <SKILL_DIR>/scripts/check.py --output /app/output --input /input/case.json` 做契约与保留项自检。

## 归一化 spec 格式（/app/work/spec.json）

字段尽量少、可省略的用默认值；节点允许只给字符串（=label）。

```json
{
  "case_id": "case-0101",
  "output_contract": { "figures": "required", "asset_mapping": "required" },
  "style": { "primary": "#2C5F8A" },
  "assets": {
    "酶": { "description": "圆形酶图标" },
    "底物": { "source": "/input/icons/substrate.svg" }
  },
  "figures": [
    {
      "id": "fig1",
      "title": "糖酵解",
      "orientation": "lr",
      "nodes": [
        { "id": "n1", "label": "葡萄糖", "type": "底物", "count": 1 },
        { "id": "n2", "label": "6-磷酸葡萄糖", "type": "底物", "count": 1 },
        { "id": "n3", "label": "释放 CO₂", "type": "底物", "count": 2 }
      ],
      "edges": [
        { "from": "n1", "to": "n2", "label": "己糖激酶" },
        { "from": "n2", "to": "n3" }
      ]
    }
  ]
}
```

要点：`nodes[].label` 是图上文字，必须与输入逐字一致；`count` 是对象数量；`edges[].label` 是连线/步骤说明，`from`/`to` 可用节点 id 或标签原文；`orientation` 取 `lr`/`tb`/`rl`/`bt` 或 `left-right`/`top-bottom` 等完整写法，或用 `grid`（`{"rows":2,"columns":2}`）；`type` 与 `assets` 的键对应，决定用哪个素材与节点形状。`assets` 每项给 `source`（现成 svg/png 文件路径，直接复用）、`description`（文字描述）或 `shape`（节点形状 `rect`/`ellipse`/`diamond`/`hexagon`，未指定时按对象类型循环分配，保证同类对象画法一致、异类可区分）。`output_contract` 若与 case.json 相同，可省略（render.py 会用 `--case` 读取）。

## 默认样式（仅当案例未指定时）

render.py 内置冻结令牌：主色 `#2C5F8A`、次色 `#5AA469`、强调 `#D98324`、警示 `#C0392B`、背景 `#FFFFFF`、描边/正文 `#1F2937`、节点底色 `#EAF1F8`；字体 `Arial, "Microsoft YaHei", "Noto Sans CJK SC", sans-serif`；节点圆角、实心三角箭头。**案例给的样式规则是权威**，默认值不得覆盖案例规定；spec 的 `style` 只覆盖需改动的令牌。

## 复用到新案例 / 新增替换图稿

新增或替换一张图时：不改 `style_config` 与 `asset_mapping` 的既有规则；新对象才新增素材符号并追加映射，其余图不动。改某个颜色/字体时，改 `style` 一处，重跑 render.py 即可全系列生效。

## 兜底（render.py 无法运行时）

若 Python 不可用或 spec 无法表达案例结构，才退化为手写 SVG：以 `templates/figure_template.svg` 为骨架，所有图**逐字复用同一段 `<defs>` 样式块与同一组 `<symbol>`**；文字逐字转义（`&`→`&amp;`、`<`→`&lt;`、`>`→`&gt;`、属性中 `"`→`&quot;`）；上下标用 `<tspan baseline-shift>`。此路径只作兜底。

## 失败与限制（如实说明，不编造）

- 生图模型无法忠实生成 PNG 时，交付 SVG，并在 result.json 的 `status`/`notes` 说明，不为此篡改 SVG 内容。
- 案例字段缺失或歧义时，保留原文逐字呈现，不臆测科学内容；在 notes 标注「不确定」。
- 只写实际状态、来源与限制，不声称完成未执行的检查。
- 预算：64 次模型请求 / 900 秒。正常路径约需 5~10 次请求（读输入、写 spec、运行脚本、补 PNG、定稿），留足余量。
