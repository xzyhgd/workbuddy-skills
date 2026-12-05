# 环境配置与恢复指南

使用离线证据、人工浏览器辅助读取或可选只读 Seller API；这些能力独立降级。只读环境检查不登录、不安装、不联网、不输出凭据、不写任何文件。

```text
python scripts/check_environment.py
python scripts/check_environment.py --workspace-root <用户确认项目目录> --probe-results <项目内脱敏状态JSON> --evidence-dir <项目内已存在证据目录>
```

项目根默认当前工作目录；相对输入路径始终相对当前工作目录，而不是--workspace-root，跨目录运行优先传项目内绝对路径。只检查指定文件/目录，不扫描个人目录；拒绝项目外、含..的路径分量、软链接/junction/重解析点、超限输入。probe最大64KiB，读取最多65537字节后拒绝超限；只允许 browser_session、human_browser_session（兼容别名）、seller_api_readonly，值仅 ready/missing/unavailable/unknown；不接收Key、Cookie、密码、账号或完整响应。重复JSON键、未知字段或冲突别名会整份拒绝，输出仅错误类别、不回显原内容。路径与文件身份检查降低竞态风险，但不是操作系统级隔离，不用于处理可被敌对进程并发替换的文件。

```json
{"browser_session":"ready","seller_api_readonly":"missing"}
```

此示例是状态输入不是在线授权证明。overall使用 ready/partial/needs_setup/unavailable；逐项状态另列。可选API缺失不阻断离线或浏览器功能。Windows目录权限检查不证明实际写入成功；证据实际保存后才可称已落盘。

## python-runtime

- 官方主页 https://www.python.org/ ，文档 https://docs.python.org/3/using/windows.html ，下载 https://www.python.org/downloads/ 。无账号/凭据。
- 安装Python≥3.10；执行版本检查再运行上面命令。Windows若python是Microsoft Store占位别名，使用已安装解释器完整路径或官方py启动器，不把壳返回0当执行成功。
- 检查标准库与本地版本，不安装第三方依赖，不读取私密环境变量。无轮换/撤销要求；版本低只补运行时。

## ozon-browser-session

- 官方主页/登录 https://seller.ozon.ru/ ，国内入口 https://seller.ozonru.cn/app 。文档 https://docs.ozon.ru/global/ ，国内文档 https://docs.ozonru.cn/global/ 。无需提供Token。
- 进入分析 → 销售什么 → 搜索查询，准确路径 `/app/analytics/what-to-sell/all-queries`。国际/国内完整入口分别为 `https://seller.ozon.ru/app/analytics/what-to-sell/all-queries` 与 `https://seller.ozonru.cn/app/analytics/what-to-sell/all-queries`。
- 用户自己的浏览器登录；只用账户已有读取权限，不索取管理员角色、不更改设置。记录查询、实际输入、窗口、筛选、城市与时间，截图全列。
- 点击输入框全选清除后输入，检查值已变，再等结果。非付费仅“时期7天”等相对窗先请用户确认，记7d_relative与决定，不编造日期。
- 页面可见与脱敏ready状态分别记录；本地脚本不能证明实时登录。PDP读取不默认“必须未登录”，使用用户正常会话，不创建新身份规避访问限制。
- 密码、Cookie与令牌仅保留浏览器/官方系统；过期由用户官方重登，权限不足请管理员处理。撤销在账户安全/会话管理中退出不需要会话。
- 403、Qrator、Captcha、滑块或自增重定向停止自动读取，由用户处理人工会话或提供导出；不换代理、域名或关闭保护绕过。

## seller-api-readonly（可选）

- 官方主页/登录/Key入口 https://seller.ozon.ru/ ，国内 https://seller.ozonru.cn/app 。进入设置 → API keys，具体菜单以用户账户现役界面为准。官方文档 https://docs.ozon.ru/global/ 。
- API基础地址国际 https://api-seller.ozon.ru ，国内 https://api-seller.ozonru.cn 。国内入口是常规服务地址，不是绕过访问控制的方案；已遭明确拒绝即停止受影响读取。
- 用户在后台建立最小权限密钥，存用户批准的安全存储/可信宿主，勿贴到对话。宿主独立实施端点白名单；若账户不能细分API权限，要披露并确认额外风险，不宣称真正只读密钥。
- 白名单仅 `POST /v3/product/list` 与 `POST /v3/product/info/list`，用于本店目录、标题、规格、价格/佣金可见字段。HTTP POST不代表写操作；运行前核对现役版本。接口未提供某字段时unknown，不尝试未授权端点。
- 不读取竞品私有成交，不以本店目录反推全市场。禁止商品导入、改价、库存修改、归档、订单处理、创建仓库、变更配送方式。
- 本地check_environment只接收seller_api_readonly脱敏状态，不读Key、不发送请求。可信宿主做最小在线探测并保留无凭据结果，状态与数据可用性分别验证。
- 认证失效/配额异常/权限不足/端点变更改用商品导出。轮换或撤销在官方API keys；不自动扩大权限、不回显请求凭据。
- 配置说明结构检查适用于1.3.0；官方账户权限菜单和端点当前可用性未在本轮线上实测，真实运行前由用户/授权宿主确认，不能以本文宣称配置已完成。

## evidence-directory

- 工作区参考 https://www.workbuddy.cn/docs/workbuddy/Overview ，无凭据。
- 选用户确认项目内目录；按evidence-schema.md建立候选包。环境检查只测存在/权限，不试写。
- 真实保存由获授权取证流程执行，原图不覆盖，来源/文件/事实互相关联，检查文件数量。
- 不可写只交待保存清单并标部分验证；恢复权限后实际保存再更新状态。无轮换/撤销。

## 费率与合规材料

OGL官方 https://global-help.ozon.com/zh/commissions/ozon-fees/ogl-rates?region=CHN ，国内 https://global-help.ozonru.cn/zh/commissions/ozon-fees/ogl-rates?region=CHN 。佣金 https://global-help.ozon.com/zh/commissions/ozon-fees/commissions?region=CHN 。物流计算 https://globalcalculator.ozonru.cn 。准确入口不等于本轮已读取；不可达时用用户后台原图/正式通知，参数记unknown或estimated。

费用和税制唯一入口current-parameters.md。需核验账户原始通知、有效合同、逐SKU费率、佣金基数和首期结算；不拿搜索摘要或第三方转载冒充官方。保护价、改价、采购、上架、物流归档均非本研究权限，另行批准后由执行流程处理。

## 功能级降级

| 功能 | 失败条件 | 降级/用户补充 | 限制标签 | 恢复与停止 |
|---|---|---|---|---|
| 离线分析 | 无候选或材料 | 只给框架，等待候选/PDP/截图 | 未验证 | 有材料重评；无材料不出需求/采购判断 |
| 本店SKU读取 | 可选API未配置或失效 | 用户导出/原图 | 部分验证 | 官方修复授权；无商品证据不推规格/费率 |
| 平台需求 | 未登录、权限/服务异常、相对窗未确认 | 用户截图/导出，先确认窗口 | 部分验证、unavailable_not_zero | 人工恢复或补证；无成交材料不确认需求 |
| PDP/竞争池 | 页面不可读或实体缺失 | URL、规格、包装、库存、ETA原图 | 未验证 | 重跑G2/G3；无实体不采购或给单点利润 |
| 参数/法规 | 官方不可读、日期/基数冲突 | 现役合同/账户通知/结算，双口径压力测试 | estimated/unknown | 澄清后重算；关键项不明不让G4通过 |
| 证据落盘 | 无项目权限或用户拒绝 | 文件清单、待保存结构 | 部分验证 | 实际保存重核；不声称完整审计包 |
| 环境检查 | 运行时缺失/版本低 | 人工记录条件 | 部分验证 | 补兼容运行时重检；不声称ready已验证 |

核验日期仅描述本指南结构复核：2026-12-05；不代表在线账号、Key、菜单、平台权限或全部法规已验证。
