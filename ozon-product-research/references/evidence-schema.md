# 候选证据包规范

每个候选建立一个独立证据包。目录名使用稳定候选 ID，不用临时页面标题替代。

```text
candidates/<candidate-id>/
├── 00_manifest.json
├── 01_demand/
├── 02_competition/
├── 03_product-delivery/
├── 04_economics/
└── 05_validation/
```

## `00_manifest.json` 最小结构

下面仅为待填模板，不包含真实候选事实。`null` 代表尚未知的值，空数组代表尚未登记证据；不是零值、已排除风险或已核验完成。版本和方法是规范元数据，不是已执行结果。

```json
{
  "schema_version": "1.1",
  "skill_version": "1.3.0",
  "candidate_id": null,
  "decision_status": "P1",
  "supporting_labels": ["recheck_required"],
  "confidence": "low",
  "created_at": null,
  "time_window": null,
  "coverage_status": "unavailable_not_zero",
  "zero_status": null,
  "data_quality": "incomplete",
  "gates": {
    "G0": "not_started",
    "G1": "not_started",
    "G2": "not_started",
    "G3": "not_started",
    "G4": "not_started",
    "G5": "not_started"
  },
  "ozon_window_decision": {
    "window_type": "unknown",
    "user_accepted": null,
    "decision_note": null,
    "platform_window_label": null,
    "observed_at": null,
    "start_at": null,
    "end_at": null,
    "status": "unknown",
    "source_ids": [],
    "artifact_ids": []
  },
  "semantic_purity": {
    "target_category": null,
    "target_cards": null,
    "organic_cards_checked": null,
    "unknown_cards": null,
    "ratio": null,
    "ratio_upper_bound": null,
    "finite_sample": null,
    "status": "unknown",
    "source_ids": [],
    "artifact_ids": []
  },
  "new_model_proxies": {
    "listing_age": {"value": null, "unit": null, "status": "unknown", "source_ids": [], "artifact_ids": []},
    "historical_reviews": {"value": null, "unit": null, "status": "unknown", "source_ids": [], "artifact_ids": []},
    "wordstat_model_terms": {"value": null, "unit": null, "status": "unknown", "source_ids": [], "artifact_ids": []},
    "existing_consumable_transactions": {"value": null, "unit": null, "status": "unknown", "source_ids": [], "artifact_ids": []}
  },
  "competitive_sample_size": null,
  "price_quantiles": {
    "P25": null,
    "P50": null,
    "P75": null,
    "currency": "RUB",
    "unit": "equivalent_single_item_landed_price",
    "method": "linear_interpolation_h=(n-1)q_zero_based_non_sales_weighted",
    "pool_boundary": null,
    "status": "unknown",
    "source_ids": [],
    "artifact_ids": []
  },
  "tax_regime": {
    "jurisdiction": null,
    "fulfillment": null,
    "payment_dates": null,
    "import_dates": null,
    "gross_net_price_basis": null,
    "VAT_basis": null,
    "duty_basis": null,
    "commission_basis": null,
    "status": "unknown",
    "source_ids": [],
    "artifact_ids": [],
    "unresolved_branches": []
  },
  "economics": {
    "parameter_reference": "references/current-parameters.md",
    "parameter_version": null,
    "scenario_artifact_ids": [],
    "price_revenue_bridge_artifact_ids": [],
    "advertising_allocation_artifact_ids": [],
    "failed_fulfillment_artifact_ids": [],
    "approved_loss_budget": null,
    "unit_total_loss_cost": null,
    "fixed_nonrecoverable_cost": null,
    "loss_budget_allocation_artifact_ids": [],
    "test_quantity_cap": null,
    "minimum_protective_price": null,
    "feasible_price_intervals": [],
    "infeasible_price_intervals": [],
    "price_boundary_check_artifact_ids": [],
    "single_threshold_safety_status": "unknown",
    "approval_artifact_ids": [],
    "backend_write_status": "not_executed",
    "status": "unknown"
  },
  "compliance": {
    "authorization_chain": null,
    "registry_applicability": null,
    "certification_scope": null,
    "honest_label_applicability": null,
    "conflicts": [],
    "status": "unknown",
    "source_ids": [],
    "artifact_ids": []
  },
  "sources": [],
  "artifacts": [],
  "facts": [],
  "competitive_quotes": [],
  "unknowns": [],
  "falsifiers": [],
  "replay_steps": []
}
```

## 状态与数值约束

- `schema_version` 为 `1.1`；`skill_version` 为 `1.3.0`。旧包复用时保留原始采集信息，按现行规则复核，不能只换版本号声称证据已升级。
- `candidate_id` 在实际证据包中必须有稳定值。日期、金额、比例、样本量未知用 `null`，不得以 `0`、空字符串或虚构日期替代；模板未填不能交付为完整证据包。
- `decision_status` 只能为 `P0`、`P1`、`P2`。P0 需 G0–G4 全部 `pass` 且批准预算和 G5 计划闭环；无阻断但任一关键门未闭环为 P1，G0 不明也禁止销售/采购；任一已证实阻断为 P2。
- `gates` 只能使用 `pass`、`conditional`、`blocked`、`unavailable`、`not_started`。G5 尚未执行不妨碍在验收计划完整时评估有限首测，但不得声称 G5 已通过。
- `supporting_labels` 只能使用 `watchlist`、`variant_only`、`recheck_required`，不改变最终决策状态。
- `confidence` 只能为 `high`、`medium`、`low`；不能代替门禁状态。
- `coverage_status` 只能为 `full_table_verified`、`top50_truncated`、`query_partial`、`filter_unreliable`、`unavailable_not_zero`、`service_error`。
- 零值或疑似空结果的`zero_status`使用`true_zero`、`filter_false_zero`、`partial_zero`、`unavailable_zero`，并保留查询及覆盖范围。非零、尚未查询或不适用时为`null`，在facts中分别标事实状态；`unavailable_zero`表示空结果无法判断，不是观测到零。
- 每个事实字段及其证据记录须标 `observed`、`estimated` 或 `unknown`。`observed` 只描述来源中实际观察的内容，不代表其推断已获证实；未知或估算不能伪装成平台实测。

## 窗口、语义和四路代理

### `ozon_window_decision`

- `window_type` 使用实际来源提供的口径；相对最近 7 天记 `7d_relative`，平台给出绝对范围时才记 `absolute`，无法辨认时为 `unknown`。
- 保存 `platform_window_label`、真实采集时间及来源/快照关联。相对窗口先停下请用户确认，记录 `user_accepted` 和 `decision_note`；未确认不得作为已接受窗口。不能擅自推导 `start_at`、`end_at`；来源未提供时两者保持 `null`。
- 实际成交、第三方估算、历史评价及搜索量分别记录，不通过统一窗口标签合并成同一事实。

### `semantic_purity`

- 按页面顺序跳过广告和重复SKU，取前8个不同SKU自然卡或直到结果结束；保留广告/重复剔除记录。`target_cards` 为确认目标品类分子，`organic_cards_checked` 为所有实际检查的分母，无法识别卡仍计入分母并记`unknown_cards`；`ratio=m/n`为下界，`ratio_upper_bound=(m+u)/n`为上界。区间跨启发阈值则补证，不静默删除未知卡。
- 分母不足 8 时 `finite_sample` 为 `true`，记录真实分子/分母；没有观察时两者为 `null`，观察到空结果才可将分母记为 `0`。分母为零时 `ratio` 必须为 `null`。
- `ratio` 使用 0–1 比例。50% 是研究启发阈值，不是平台标准或统计显著性；不足时先复核词义及对照词。缺侧栏不是硬性否决，也不豁免语义/PDP 检验。

### `new_model_proxies`

- 四项分别记录上市时长、整机历史评价、Wordstat 机型词、同机型既有耗材站内成交；每项记录值、单位、地区/查询词、窗口、覆盖和来源/快照关系。
- 同机型兼容性、历史评价共享池及耗材成交来源需单独核验。整机 7 天零买家不能独自否决配件。
- 四路不得相加，不得换算成装机量；缺失项保持 `unknown`。同源转载或共享池不能增加独立证据数量。

## 竞争报价与分位数

每条 `competitive_quotes` 报价至少保存以下字段；未知值用 `null`，并在字段状态中明确未知。

- `quote_id`、`source_ids`、`artifact_ids`、`seller_id`、`sku_id`、`review_pool_id`、`duplicate_group_id`。
- PDP 路径/真实 URL、标题、包装数、材质、兼容范围、发货地、库存、ETA、采集时间。
- 展示价、实核到手总价、运费及优惠条件、币种、等效单件到手价与换算依据；个人优惠、会员和限时促销与常态报价区分。
- `pool_role`：`main`、`low_price_sensitivity`、`official_reference`、`pending_verification`、`excluded`；附 `exclusion_reason` 和可持续性状态。
- 同款入口 `Есть дешевле от N ₽` 的展开及 PDP 核验快照。展示起价不等于核验成功。

`competitive_sample_size` 是主池合格、去重后的实际报价数量，必须能与主池 `quote_id` 清单相互核对。重复 SKU 展示不得重计；不同卖家报价可保留，但共享评价池必须标关系，不作为多份独立评价事实。低库存残卡、官方溢价、未核验报价不计入主池样本量。

`price_quantiles.pool_boundary` 在实际包中须包含目标规格/兼容范围、包装换算、卖家与履约层、观察时间、报价条件、主池报价 ID、剔除报价 ID 及原因。库存低于 3 件的残卡标可持续性不足，从主池剔除，保留低价压力敏感性分析；这是启发阈值，不是科学定律。

- 对已排序主池等效单件到手价使用线性插值：`h=(n-1)q`，零基索引，按 `h` 的小数部分在相邻价格间插值。P25/P50/P75 的 q 分别为 0.25/0.50/0.75。
- P25/P50/P75 用于保守/基准/乐观售价情景，币种为 RUB，单位为等效单件到手价。无法确定的分位数为 `null` 且状态为 `unknown`；不能补造数据。
- 这些是指定样本池的非销量加权分位数，不是全市场分位数。`n<3` 为低置信且不得批准首测；`3<=n<8` 置信度最高为中；更多样本不自动获得高置信。

## 税制与经济输入

`tax_regime` 不预填税率。`jurisdiction`、`fulfillment`、`payment_dates`、`import_dates` 记录真实或预计口径及对应状态；跨年或生效日期不明时保留适用分支，不把预计日期记成实际日期。

- `gross_net_price_basis`：售价含税/未税及其依据。
- `VAT_basis`、`duty_basis`：适用性、计税基数、币种、是否已包含和依据；不适用也需来源。
- `commission_basis`：含税/未税、适用类目/履约、计费基数、是否已包含在 K 中及依据。
- `status` 和 `source_ids` / `artifact_ids`：逐字段追溯适用官方材料或账户证据；来源日期和有效范围不明不能宣称闭环。
- `unresolved_branches`：税制/佣金基数不明时并列双口径或实际可能适用的分支，注明各分支输入与未知项；不得为了单点利润默选最有利口径。

所有经济公式、费率、税率、档位阈值、保护售价和数量上限规则只引用 `references/current-parameters.md`，模型保存其版本和具体输入的证据关联，不在本规范另设常数。

经济 artifact 必须记录三情景、买家到手价到卖家收入的桥接式、优惠/税费/运费承担方与证据；买家单列支付且不归卖家的费用不可作为收入。记录取消/退款后不可退物流、失败分支广告、处理和销毁费用，以及失败利润中的赔偿/回收额、适用条件和状态；统一广告成本与CPA的分母，覆盖未成交投放，不混用分支扣除和期望值再扣。退费逐项匹配已列支出；商品 COGS 只扣一次，不能与全损成本重复扣。全损预算须经用户批准，数量上限按入口公式向下取整，未知输入不产出可执行单点结果。

`minimum_protective_price`仅是建议值；按参数入口同时保存可行/不可行售价区间与各跳档、拟售/促销价格的回代artifact。价格高于单点最低值不必然盈利；`single_threshold_safety_status`使用observed/estimated/unknown，只有在计划售价全区间证明满足保守目标时才能建议单一后台阈值。批准记录和后台执行记录分开，研究流程`backend_write_status`保持`not_executed`，不能把计算、数据库接入或建议批准写成后台设置已完成。

## 合规证据

`compliance` 保存品牌授权链、登记册适用性、认证范围、诚实标签适用范围与来源；逐项记录商品/地区/渠道/日期边界。未注册自有品牌不是自动侵权事实，也不是无侵权证明。数据库接入不等于核验完成或上架批准。

官方材料与账户证据冲突时，`conflicts` 记录双方来源 ID、快照 ID、适用范围、日期、争议点及待澄清事项；未澄清时维持 `unknown` / P1，不丢弃不利来源。

## 来源、事实与 artifact 关联

每个 `sources` 条目至少包含以下信息。

| 字段 | 要求 |
|---|---|
| `source_id`、`source_type` | 稳定唯一 ID；区分官方文档、适用账户实测、前台 PDP、第三方估算、供应商材料等 |
| `url_or_page_path`、`collected_at` | 来源真实路径及实际采集时间；不可用时保留未知原因，不猜 URL |
| `query_terms`、`time_window`、`filters`、`verification_city` | 原始查询、窗口、筛选和城市；不适用须说明 |
| `sample_size`、`coverage_status`、`status` | 真实样本量、覆盖边界和 observed/estimated/unknown |
| `artifact_ids` | 指向原始快照、导出或文本文件，不能仅口述“有证据” |
| `origin_source_id`、`independence_group_id`、`independence_note` | 标明原始来源和依赖关系；未确认独立性时明确未知 |

每个 `artifacts` 条目保存 `artifact_id`、相对文件路径、文件类型、实际采集/保存时间、`source_ids`、原始/衍生属性，以及可选哈希对象、算法和计算时间。来源与 artifact 应能双向核对，路径不存在不能称已落盘。

每个 `facts` 条目保存 `field_path`、`value`、`unit`、`status`、`source_ids`、`artifact_ids`、观察时间/窗口、覆盖/适用边界及推断说明。数值有冲突时保留各来源值，不覆盖为一个伪确定值。`unknowns`、`falsifiers` 和 `replay_steps` 也须关联相关字段与来源；没有实际反证时不能把空数组解释为已排除所有风险。

独立证据不是转载数量：转载同一报告、镜像 API、同一统计表的不同截图及共享评价池，都须标同源或依赖关系；只在采集过程、原始数据和覆盖对象确有独立性时才可计为独立支持。

后台货号进入决策证据时，须关联前台 PDP：真实 URL/路径、标题、规格、包装数、材质、兼容、发货地、库存、ETA 与快照。不能用后台货号名称推断物理规格。

## 文件与落盘要求

- 原始截图、导出或文本快照不得被后处理覆盖；衍生数据另建关联记录。
- 经济模型保存输入、参数版本、三情景和失败成本；计算结果不是输入证据。
- D0、D7、D28 分开保存，使用相同口径字段，明确实际日期与相对标签。
- 无权限或未实际创建 artifact 时，交付列出待保存目录/文件名，标“部分验证”；不得写“证据包已完成”或“已核验上线”。
