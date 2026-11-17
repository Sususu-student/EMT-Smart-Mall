# 智选商城 · 智能导购 Agent 电商平台

> 以对话为核心交互方式的电商系统：用户可以直接逛、搜、加购、下单，也可以把预算和场景告诉导购 Agent，让它完成需求澄清、商品检索、推荐理由生成、多商品对比、场景搭配与订单查询。

题目对应：**基于大语言模型的智能导购 Agent 设计与实现——以电商平台为落地场景**。

![首页](docs/screenshots/home.png)

| 对话导购 | 对比决策 |
| --- | --- |
| ![对话导购](docs/screenshots/chat.png) | ![对比决策](docs/screenshots/compare.png) |

| 商品列表 | 后台仪表盘 |
| --- | --- |
| ![商品列表](docs/screenshots/products.png) | ![后台仪表盘](docs/screenshots/admin.png) |

![Agent 配置](docs/screenshots/agent-config.png)

---

## 目录

1. [项目亮点](#1-项目亮点)
2. [技术栈](#2-技术栈)
3. [快速启动](#3-快速启动)
4. [演示路径](#4-演示路径)
5. [系统结构](#5-系统结构)
6. [Agent 设计](#6-agent-设计)
7. [主要接口](#7-主要接口)
8. [数据模型](#8-数据模型)
9. [Agent 评测](#9-agent-评测)
10. [测试与构建](#10-测试与构建)
11. [部署](#11-部署)
12. [边界说明](#12-边界说明)
13. [后续可扩展](#13-后续可扩展)

---

## 1. 项目亮点

### 1.1 导购 Agent

| 能力 | 实现 |
| --- | --- |
| 多轮对话与槽位记忆 | 会话槽位持久化，支持品类 / 预算 / 品牌 / 场景 / 功能偏好，指代消解（A 款、第二个、前两个） |
| 意图识别 | LLM 分类 + 强规则兜底/纠偏，**9 类意图**（含场景搭配与协助下单） |
| 主动澄清 | 缺少品类或预算时先追问，再检索 |
| 商品检索 | MySQL / H2 结构化过滤 + 关键词 / 功能 / 场景 / 评分 / 销量加权排序 |
| 个性化推荐 | 用户偏好（品类 / 场景 / 品牌）参与排序，对话中显示"已应用偏好" |
| 可解释推荐 | 推荐理由只引用数据库真实字段，输出前做价格、库存、属性一致性校验 |
| 对比决策 Agent | 结构化对比矩阵、枚举/数值归一化、可调权重、雷达图与决策建议 |
| **场景搭配 Agent** | 用户给出场景（海边度假 / 通勤办公 / 居家健身 / 约会穿搭 / 露营出行）与预算，Agent 按品类角色权重分配预算、组合整套商品，可一键加购 |
| Agent 协助下单 | 对话中预览购物车 / 地址 / 配送方式，用户回复「确认下单」后创建订单 |
| 幻觉治理 | 输入结构化、检索真实化、输出校验化、LLM 不可用降级四层 |
| 执行过程可视化 | 每一步写入 `agent_execution_log`，WebSocket 实时推送 |

### 1.2 电商业务闭环

| 能力 | 实现 |
| --- | --- |
| 交易全链路 | 注册登录、改密、找回密码、商品、收藏、购物车、地址、订单、模拟支付、物流单号、评价、售后、后台管理 |
| 模拟支付闭环 | 创建支付单 → 支付网关回调 → 订单已支付 → 通知用户，支持幂等回调 |
| 订单超时关闭 | `@Scheduled` 定时扫描，超时订单自动关闭并**回滚库存**；订单详情页有倒计时 |
| 配送方式 | 标准配送免运费 / 加急配送 12 元，计入订单总额 |
| **实时客服** | 买家在订单详情联系卖家，基于 WebSocket 双向实时会话，含未读数、已读状态、断线重连 |
| **降价提醒** | 商品详情可开启降价监控，每日定时扫描，降价超过阈值推送站内通知 |
| 消息通知 | 支付成功、订单发货、售后处理、新售后申请、降价提醒的站内通知与未读数 |

### 1.3 买卖家与后台

| 能力 | 实现 |
| --- | --- |
| 买卖家角色 | 注册时可选买家 / 卖家；卖家工作台拆分为**商品管理 / 店铺订单 / 客服消息 / 数据分析**四个独立页面 |
| 商品图片 | 卖家上传本地图片（非 URL），后端落盘并统一经 `/uploads/**` 提供；商品主图另有一份本地兜底图，断网自动回退不破图 |
| 发货流程 | 卖家按订单项粒度发货，填写物流公司与单号，买家端同步流转状态 |
| 后台运营 | 商品 / 分类 / 订单 / 售后 / 评价 / 用户 / 会话审查 / Agent 日志 / 统计 |
| Agent 配置后台 | Prompt 模板在线编辑与恢复默认、模型 / 温度切换、工具清单、模型运行状态 |
| **数据分析** | 买家端「消费画像」（消费结构环形图、偏好雷达、关键词云）；卖家端「经营分析」（KPI、趋势、商品象限、评分分布、转化漏斗） |

### 1.4 产品体验

| 能力 | 实现 |
| --- | --- |
| 前后台分栏 | 商城页（首页 / 列表 / 详情 / 对话）保持顶部导航全宽；账户与卖家页面统一改为**左侧栏布局**，按角色动态显示菜单 |
| 深色模式 | 全站白天 / 黑夜切换，基于 CSS 变量的语义色体系，跟随系统偏好并持久化 |
| 加载骨架屏 | 首页与商品列表在数据返回前渲染骨架占位，避免布局跳动 |
| 分页参数校验 | 页码 / 每页条数非法时直接返回 400 并说明原因，不再静默纠正 |
| 登录态续期 | JWT 过期后自动静默刷新并重放原请求，并发 401 只刷新一次 |
| 无 Key 可运行 | 未配置 DeepSeek API Key 时自动切换规则引擎，全部功能可演示 |
| 无障碍 | 统一焦点框、`prefers-reduced-motion` 降级位移动画 |

---

## 2. 技术栈

**后端**：Java 17 · Spring Boot 3.3.5 · MyBatis-Plus 3.5.7 · LangChain4j 1.0.1（OpenAI 兼容接口）· JWT（jjwt 0.12.6）· WebSocket · SpringDoc · MySQL 8（默认）/ H2（测试备选）

**前端**：Vue 3.5 · TypeScript 5.5 · Vite 5.4 · Element Plus 2.8 · Pinia · Vue Router 4 · ECharts 5 · Axios

**默认数据库为本地 MySQL 8**，首次启动自动建表并导入种子数据；H2 仅保留给自动化测试和应急演示。

---

## 3. 快速启动

### 3.1 环境

- JDK 17+
- Maven 3.9+
- Node.js 18+
- MySQL 8（默认数据源，需先创建 `smart_mall` 数据库）

### 3.2 创建 MySQL 数据库

用 Navicat 连接本机 MySQL，或执行：

```sql
CREATE DATABASE smart_mall DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

也可以直接运行 `db/mysql-init.sql`。项目默认连接参数：

```text
host: localhost
port: 3306
database: smart_mall
user: root
password: 123456
```

如果密码不是 `123456`，启动前设置 `MYSQL_PASSWORD`。

### 3.3 启动后端（默认 MySQL，自动建表并导入数据）

```bash
cd backend
mvn spring-boot:run
```

首次启动会自动：

- 连接 `smart_mall`
- 执行 `db/schema.sql` 建表（**24 张表**）
- 按需创建 MySQL 查询索引、做增量列迁移
- 导入 21 个分类（13 个叶子品类）、**138 件商品**、**1480 条评价**、20 个品牌、演示用户 / 地址 / 订单

后端：<http://localhost:8080>  
Swagger：<http://localhost:8080/swagger-ui.html>  
Navicat 刷新 `smart_mall` 即可看到全部表和数据。

可选 H2 应急模式（不需要 MySQL）：

```powershell
$env:SPRING_PROFILES_ACTIVE="h2"; mvn spring-boot:run
```

H2 数据在 `backend/data/smartmall.mv.db`，控制台 <http://localhost:8080/h2-console>。

### 3.4 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 <http://localhost:5173>。Vite 已配置 `/api`、`/ws`、`/uploads` 代理到 `8080`。

> 同一端口上只保留一个 Vite 实例。用 IDEA 和命令行各起一次会出现两个 `vite` 进程（一个监听 IPv4、一个监听 IPv6），浏览器可能拿到旧的那份代码，表现为"改了没变化"。

### 3.5 演示账号

| 角色 | 用户名 | 密码 | 说明 |
| --- | --- | --- | --- |
| 买家 | `demo` | `Demo@123` | 已预置收货地址、购物车、收藏、偏好和多笔历史订单 |
| 卖家 | `seller` | `Seller@123` | 星野优选，已预置在售商品，可进入卖家工作台管理商品与订单 |
| 管理员 | `admin` | `Admin@123` | 平台后台与 Agent 配置 |

登录后按角色自动跳转：买家进商城首页，卖家进 `/seller` 商品管理，管理员进 `/admin` 后台。

### 3.6 接入大模型（可选）

```bash
# Linux / macOS
export DEEPSEEK_API_KEY=sk-xxxx

# Windows PowerShell
$env:DEEPSEEK_API_KEY="sk-xxxx"
```

相关配置在 `backend/src/main/resources/application.yml` 的 `llm` 节点：

```yaml
llm:
  api-key: ${DEEPSEEK_API_KEY:}
  base-url: ${DEEPSEEK_BASE_URL:https://api.deepseek.com/v1}
  model: ${DEEPSEEK_MODEL:deepseek-v4.1-flash}
  fast-model: ${DEEPSEEK_FAST_MODEL:}
  temperature: 0.3
  timeout-seconds: 30
  short-task-max-tokens: 512
  gen-task-max-tokens: 1600
  max-consecutive-failures: 3
  cooldown-seconds: 60
```

**安全约定：不要把真实 Key 写进配置文件**，只通过环境变量注入。

Key 无效、配额用尽或网络不通时，`/api/agent/status` 会返回 `failCount` 与 `lastError`，同时系统自动降级为规则引擎，前端显示"规则引擎模式"，交易功能不受影响。

---

## 4. 演示路径

**导购 Agent（约 5 分钟）**

1. 登录 `demo / Demo@123`，进入「智能导购」。
2. 输入 `我想买个耳机，跑步用` → Agent 追问预算。
3. 输入 `300以内，要防水` → 返回商品卡片，右侧执行轨迹实时更新。
4. 点击 `帮我对比前两个` → 返回对比结论，可进入对比页看矩阵和雷达图，拖动权重滑杆重新计算。
5. 输入 `周末去海边玩，预算 800` → **场景搭配**：返回整套商品、品类角色、合计金额与是否超预算，可一键加购整套。

**交易闭环（约 3 分钟）**

6. 商品卡片「加购」→ 购物车结算 → 选择标准 / 加急配送 → 提交订单 → 选择支付宝 / 微信 / 银行卡模拟支付 → 支付回调成功。也可以直接对 Agent 说"帮我下单"，预览后回复"确认下单"。
7. 未支付订单在订单详情页有倒计时，超时后由定时任务自动关闭并回滚库存。
8. 在订单详情点「联系卖家」，与卖家账号实时对话（另开一个浏览器窗口用 `seller` 登录，进入「客服消息」）。

**卖家与后台（约 3 分钟）**

9. 用 `seller / Seller@123` 登录 → 卖家工作台：
   - **商品管理**：发布商品（上传本地图片）、编辑、上下架
   - **店铺订单**：待发货订单列表 → 填写物流公司与单号发货
   - **数据分析**：KPI、销售趋势、商品象限、评分分布、转化漏斗
10. 用 `admin / Admin@123` 登录 → 后台仪表盘、商品 / 分类 / 订单 / 售后 / 评价 / 用户管理、会话审查、Agent 配置、Agent 执行日志。

---

## 5. 系统结构

```
G:\EMT
├── backend/                        Spring Boot 后端
│   ├── src/main/java/com/smartmall
│   │   ├── auth/                   JWT、登录拦截、@PublicApi 权限注解
│   │   ├── user/                   用户、地址、偏好、收藏、足迹
│   │   ├── product/                商品、分类、评价
│   │   ├── brand/                  品牌档案
│   │   ├── cart/                   购物车
│   │   ├── order/                  订单、库存、超时关闭、发货
│   │   ├── payment/                模拟支付与回调
│   │   ├── aftersale/              售后申请与审核
│   │   ├── notification/           站内通知
│   │   ├── agent/                  导购 Agent / 对比 Agent / 场景搭配 / WebSocket / LLM
│   │   ├── analytics/              买家消费画像、卖家经营分析
│   │   ├── customer/               实时客服（会话 + /ws/cs）
│   │   ├── pricewatch/             降价提醒
│   │   ├── seller/                 卖家商品与订单发货
│   │   ├── admin/                  后台管理、统计
│   │   ├── upload/                 图片上传
│   │   ├── config/                 数据源索引初始化、静态资源映射
│   │   ├── seed/                   种子数据导入
│   │   └── common/                 统一响应、异常、分页参数校验、工具
│   ├── src/main/resources
│   │   ├── db/schema.sql           兼容 H2 / MySQL 的建表脚本（24 张表）
│   │   └── seed/
│   │       ├── catalog.json        138 件商品数据
│   │       └── brands.json         20 个品牌档案
│   └── src/test/                   全链路集成测试
├── frontend/                       Vue 3 前端
│   ├── public/fonts/               自托管字体（思源宋体分片 + Inter）
│   ├── src/api/                    接口封装
│   ├── src/layouts/                StoreLayout（商城）/ UserLayout（侧栏）/ AdminLayout
│   ├── src/styles/                 设计 token、字体、Element Plus 覆盖、深色模式
│   ├── src/stores/                 auth / cart / compare / theme
│   ├── src/views/                  商城、对话、对比、订单、售后、客服
│   ├── src/views/seller/           卖家工作台（商品 / 订单 / 数据分析）
│   ├── src/views/admin/            后台管理
│   └── src/components/             商品卡片、骨架屏、执行轨迹、雷达图、场景搭配卡、客服面板等
├── evaluation/                     Agent 评测用例与报告
├── docs/                           截图、答辩手册
├── db/mysql-init.sql               创建数据库脚本
└── scripts/                        商品数据生成、演示数据生成、浏览器冒烟
```

### 5.1 页面与路由

| 布局 | 路由 | 说明 |
| --- | --- | --- |
| StoreLayout | `/`、`/products`、`/search`、`/product/:id`、`/cart`、`/checkout`、`/order/:id`、`/chat`、`/compare` | 商城页，顶部导航全宽 |
| UserLayout | `/profile`、`/orders`、`/after-sales`、`/messages`、`/seller`、`/seller/orders`、`/seller/analytics` | 左侧栏，按角色动态显示菜单 |
| AdminLayout | `/admin`、`/admin/products`、`/admin/categories`、`/admin/orders`、`/admin/after-sales`、`/admin/reviews`、`/admin/users`、`/admin/conversations`、`/admin/agent-config`、`/admin/agent-logs` | 后台侧栏 |

### 5.2 视觉设计系统

前端 UI 采用「暖白 + 品牌橘」的极简编辑风格，关键约定：

| 维度 | 方案 |
| --- | --- |
| 标题/大字 | 思源宋体 Noto Serif SC 700，`--font-serif` |
| 数字/英文 | Inter 400-700 + 表格数字，`--font-digit`（价格、销量、折扣、统计值） |
| 正文 | Inter + 系统中文黑体，`--font-sans` |
| 背景/卡片 | 浅卡其底 `--bg` + 纯白卡片 + 极浅投影 `--shadow-card` |
| Hover | 卡片上浮 6px、图片放大 1.05、阴影加深，仅 `hover:hover` 设备生效 |
| 品类图标 | 单色线性 SVG，跟随 `currentColor`，选中态转品牌橘 |
| 顶部导航 | 吸顶 + `backdrop-filter` 毛玻璃，滚动后公告条收起、背景更透 |
| AI 气泡 | 品牌色极浅底 + 3px 品牌色左边框，与用户消息强区分 |
| 执行轨迹 | 进行中节点呼吸红点、渐变连接线、节点淡入 |
| **深色模式** | 全部颜色走 CSS 变量语义化（`--surface`、`--text-1`、`--on-ink` 等），`html.dark` 覆盖，切换后持久化 |
| 加载骨架屏 | `ProductCardSkeleton` 组件，微光扫过动画，深色模式下自动换色 |
| 无障碍 | 统一焦点框、`prefers-reduced-motion` 降级位移动画 |

字体全部自托管在 `frontend/public/fonts/`，离线可用；思源宋体按 Google Fonts 的 unicode-range 分片存放，浏览器只下载页面实际用到的分片。

---

## 6. Agent 设计

### 6.1 导购 Agent 主流程

```
用户消息
  → 加载会话槽位与最近 10 轮记忆
  → 意图识别（LLM + 规则）
  → 槽位提取 / 合并（LLM + 规则）
  → 缺失品类 / 预算 → 主动澄清
  → 按意图分发：
      search_product → 商品检索（结构化过滤 + 加权排序）
      scene_plan     → 场景搭配（预算分配 + 整套组合）
      compare        → 对比 Agent
      add_to_cart / checkout → 购物车与下单预览
      query_order    → 订单查询
  → 推荐理由生成（LLM 或模板）
  → 字段校验（价格 / 库存 / 属性 / 绝对化表述）
  → 保存会话与执行日志
  → WebSocket 推送每一步
```

意图共 9 类：

| intent | 含义 |
| --- | --- |
| `search_product` | 商品检索 |
| `compare` | 商品对比 |
| `ask_detail` | 商品详情 |
| `query_order` | 订单查询 |
| `add_to_cart` | 加入购物车 |
| `checkout` | 协助下单 |
| `chitchat` | 闲聊 |
| `clarify` | 澄清需求 |
| `scene_plan` | 场景搭配 |

### 6.2 槽位

```json
{
  "categoryId": "cat_headphone",
  "categoryName": "蓝牙耳机",
  "keyword": null,
  "brand": null,
  "scene": "跑步",
  "minPrice": null,
  "maxPrice": 300,
  "features": ["防水"],
  "budgetUnlimited": false,
  "askedBudget": true,
  "lastProductIds": ["p_headphone_01", "p_headphone_02"]
}
```

槽位随会话持久化；`lastProductIds` 支持"对比前两个""把第一款加购""这个怎么样"等指代。

### 6.3 对比 Agent

- 维度来自品类 `attribute_schema`：价格、评分 + 品类参数（续航、防水、重量、降噪等）
- 数值型 min-max 归一化；枚举型按选项顺序归一化；方向支持越高越好 / 越低越好
- 综合分 = Σ(权重 × 归一化值) / Σ权重 × 100
- 可调权重（0.1–3.0），支持前端滑杆重算
- 建议由 LLM 生成并校验价格，失败时使用模板结论
- 跨品类对比在前后端都会被拦截：品类不同则参数维度不可比，返回 400 并给出具体原因
- 每个阶段写入 `agent_execution_log`

### 6.4 场景搭配 Agent

这是本项目与普通"问答式客服"最不同的部分。

**场景定义**：5 个预设场景，每个场景由若干「品类角色 + 预算权重」组成。

| 场景 | 组成（角色 · 预算权重） |
| --- | --- |
| 海边度假 | 护肤 0.30 · 耳机 0.35 · 背包 0.35 |
| 通勤办公 | 键盘 0.40 · 耳机 0.40 · 背包 0.20 |
| 居家健身 | 瑜伽垫 0.35 · 耳机 0.40 · 手表 0.25 |
| 约会穿搭 | 护肤 0.40 · 手表 0.35 · 背包 0.25 |
| 露营出行 | 背包 0.40 · 跑鞋 0.35 · 咖啡 0.25 |

**流程**：

1. 关键词扫描识别场景（如"海边""度假"→ `beach`）
2. 用正则从用户话里提取预算（如"预算 800"→ 800）
3. 按角色权重分配预算，逐项挑选：在剩余预算上限内，选评分最高、销量最好的在售有库存商品
4. 汇总总价，判断是否超预算
5. 由大模型生成 2–3 句推荐理由（不可用时回落到模板）

**为什么不用大模型直接推荐？** 因为商品必须真实存在且买得到。所有商品都由代码从数据库里选，大模型只负责"为什么这样搭"的表述。这样既保留了自然语言的解释力，又保证不会推荐出不存在的商品。

**边界**：用户说出的场景不在 5 个预设里（如"要去跑步比赛"）时，会退化到普通检索。这是已知局限，改进方向是用模型把自由描述归一化到场景或品类。

### 6.5 幻觉治理四层

1. **输入层**：意图 / 槽位只输出结构化 JSON，不让模型生成商品事实
2. **检索层**：商品名称、价格、库存、参数全部来自数据库
3. **生成层**：Prompt 强制引用真实字段，禁止编造价格 / 库存 / 评分
4. **校验层**：`FieldValidator` 正则校验价格与库存、检查属性引用、拦截绝对化表述；不通过则模板兜底

另外，LLM 连续失败 3 次会熔断 60 秒，期间自动降级为规则引擎，不影响下单等基础功能。

---

## 7. 主要接口

| 模块 | 接口 |
| --- | --- |
| 认证 | `POST /api/user/register`、`POST /api/user/login`、`POST /api/user/reset-password`、`POST /api/user/refresh` |
| 用户 | `GET/PUT /api/user/profile`、`PUT /api/user/password`、`/api/user/address`、`/api/user/preference`、`/api/user/favorites`、`/api/user/history` |
| 商品 | `GET /api/product/list`、`/api/product/{id}`、`/api/product/category`、`/api/product/search`、`/api/product/batch`，评价 `POST/GET /api/product/{id}/review` |
| 品牌 | `GET /api/brand/list`、`/api/brand/{id}`、`/api/brand/by-name` |
| 购物车 | `GET/POST /api/cart`、`PUT /api/cart/{id}`、`PUT /api/cart/select` |
| 订单 | `POST /api/order`、`GET /api/order/list`、`PUT /api/order/{id}/pay`、`/cancel`、`/confirm` |
| Agent | `POST /api/agent/chat`、`POST /api/agent/compare`、`GET /api/agent/conversations`、`/turns`、`GET /api/agent/logs`、`GET /api/agent/status` |
| WebSocket | 对话 `ws://localhost:8080/ws/agent?token=JWT&conversationId=...`；客服 `ws://localhost:8080/ws/cs?token=JWT` |
| 实时客服 | `POST /api/cs/open`、`GET /api/cs/conversations`、`GET /api/cs/conversations/{id}/messages`、`POST /api/cs/conversations/{id}/read`、`GET /api/cs/unread` |
| 降价提醒 | `POST /api/price-watch/{productId}`、`GET /api/price-watch/{productId}` |
| 数据分析 | `GET /api/analytics/buyer`、`GET /api/analytics/seller?days=7/30/90` |
| 售后 | `POST /api/after-sale`、`GET /api/after-sale`、`GET /api/after-sale/order/{orderId}` |
| 支付 | `POST /api/payment/orders/{orderId}`、`POST /api/payment/callback`、`GET /api/payment/{paymentNo}` |
| 通知 | `GET /api/notification`、`GET /api/notification/unread-count`、`PUT /api/notification/{id}/read`、`PUT /api/notification/read-all` |
| 上传 | `POST /api/upload/image`（multipart，≤ 5 MB） |
| 卖家 | `GET /api/seller/overview`、`GET/POST /api/seller/products`、`PUT/DELETE /api/seller/products/{id}`、`PUT /api/seller/products/{id}/status`、`GET /api/seller/orders`、`GET /api/seller/orders/{id}`、`POST /api/seller/orders/{id}/ship` |
| 后台 | `GET /api/admin/stats`、`/products`、`/categories`、`/orders`、`/after-sales`、`/reviews`、`/users`、`/conversations`、`/agent-logs` |
| Agent 配置 | `GET/PUT /api/admin/agent/prompts`、`GET /api/admin/agent/tools`、`GET/PUT /api/admin/agent/model` |

**通用约定**：

- 统一响应体 `{ "code": 0, "message": "ok", "data": ... }`
- 分页参数 `pageNo` / `size` 非法（`pageNo < 1`、`size < 1` 或 `size` 超过接口上限）时返回 **400**，并在 `message` 中说明原因，不再静默纠正
- 401 表示未登录或令牌失效，前端会自动尝试刷新令牌后重放请求

完整参数与响应以 Swagger 为准。

---

## 8. 数据模型

共 **24 张表**。

**用户与偏好**：`sys_user`、`user_address`、`user_preference`、`browse_history`、`user_favorite`

**商品**：`category`、`product`、`product_image`、`product_review`、`brand`

**交易**：`cart_item`、`orders`、`order_item`、`after_sale`、`payment_record`、`notification`、`price_watch`

**Agent**：`conversation`、`dialogue_turn`、`agent_execution_log`、`agent_prompt`、`compare_record`

**客服**：`cs_conversation`、`cs_message`

其中 `product.seller_id` 关联卖家，`sys_user.role` 取值为 `USER`（买家）/ `SELLER`（卖家）/ `ADMIN`（管理员）。

商品参数以 JSON 文本存储在 `product.attributes`，品类维度定义在 `category.attribute_schema`，因此同一套对比算法可适配不同品类。

`cs_conversation` 以 `(order_id, buyer_id, seller_id)` 唯一索引保证同一订单同一买卖双方只有一个会话；`price_watch` 以 `(user_id, product_id)` 唯一索引保证不会重复监控。

---

## 9. Agent 评测

`evaluation/cases.json` 包含 **45 条对话用例**和 5 项接口检查。

```bash
# 先启动后端，再运行
node evaluation/run-eval.mjs
```

用例分 4 组：

| 分组 | 前缀 | 内容 |
| --- | --- | --- |
| 检索 | S01–S18 | 单轮检索、澄清、多轮槽位补全、各类品类与预算组合 |
| 对话 | D01–D18 | 详情、加购、订单、对比、闲聊、指代、协助下单 |
| 边界 | E01–E04 | 极端预算、空结果、超范围品类 |
| 场景 | P01–P05 | 场景搭配成功率、商品数量、预算约束、理由长度，以及不应误判为场景的对照用例 |

输出在 `evaluation/reports/`：

- `report-*.json`：完整结果
- `report-*.md`：通过率、分组结果、接口检查、失败明细
- `manual-review-*.csv`：推荐相关性人工评分表（1-5 分）

可用 `--limit=10`、`--only=S01,D08` 做快速调试，`--strict` 让失败用例返回非零退出码。

### 9.1 评测结果

最近一次完整评测（2026-11-17，报告 `evaluation/reports/report-2026-11-17T00-42-14.md`）：

| 指标 | 结果 |
| --- | --- |
| 用例 | 45 条，通过 45 条 |
| 通过率 | **100%** |
| 自动断言 | **152 / 152** |
| 意图准确率 | 100% |
| 槽位字段准确率 | 100% |
| 商品结果符合率 | 100% |
| 回复条件符合率 | 100% |
| 接口检查 | 5 / 5 |
| 平均 / P95 耗时 | 86 ms / 105 ms |

**关于耗时的说明**：上述耗时是**规则引擎模式**下的数据（单轮 20–100 ms）。LLM 模式下同一套用例平均 27.5 秒、P95 60 秒，瓶颈在推理模型的输出开销，详见 9.2。

**关于通过率的说明**：45 条用例是开发过程中逐步补充的，针对性调优无法完全排除，100% 不代表真实泛化能力。更客观的评估需要从真实日志采样并人工标注的测试集。

> 想复现 LLM 模式的数字，需要配置有效的 `DEEPSEEK_API_KEY`（或兼容网关的 Key）。可用 `GET /api/agent/status` 查看当前模式：`mode` 为 `llm` 且 `failCount` 为 0 时才是真正的大模型结果。

### 9.2 LLM 延迟优化

初测 LLM 模式平均 36.9 秒/轮，拆解单轮耗时后发现瓶颈在「推荐理由生成」（31.6 秒中占 25.7 秒）。做了三项优化：

| 优化 | 做法 | 效果 |
| --- | --- | --- |
| 输出 token 上限 | 短任务 512、生成任务 1600，抑制推理模型无界输出 | 降低单次调用时长 |
| 短任务走快速模型 | 意图识别、槽位提取、闲聊改走 `completeFast`，可配 `DEEPSEEK_FAST_MODEL` | 短任务不再等长推理 |
| 推荐理由并发化 | 单次长调用拆成每个商品一个短并发请求 | 25.7s → 约 13s |

优化后同一套用例：**平均 27.5s（↓25.4%）、P95 60.0s（↓28%）**，准确率指标保持不变。

> 剩余延迟主要来自推理模型本身的思考开销与第三方网关波动。若要进一步降速，建议把 `DEEPSEEK_FAST_MODEL` 指向一个非推理模型，或在演示时直接使用规则引擎模式。

---

## 10. 测试与构建

```bash
# 后端：编译 + 全链路集成测试
cd backend
mvn test

# 后端打包
mvn -DskipTests package
java -jar target/smart-guide-mall.jar

# 前端：类型检查 + 生产构建
cd frontend
npm run typecheck
npm run build
npm run preview

# 可选：重新生成商品种子数据（会覆盖 backend/src/main/resources/seed/catalog.json）
node scripts/generate-catalog.mjs

# 可选：为演示账号生成历史订单 / 浏览 / 收藏等演示数据（需本地 MySQL 已就绪）
python scripts/gen-demo-analytics.py
```

> `gen-demo-analytics.py` 生成的数据可通过备注 `[DEMO]` 识别，便于随时清理；数据分析页面会标注"统计基于演示数据"。

后端测试共 **16 个测试方法**：

| 测试类 | 数量 | 覆盖内容 |
| --- | --- | --- |
| `SmartMallFlowTest` | 1 | 全链路集成：登录 → 多轮澄清 → 检索推荐 → 对比评分 → 偏好个性化 → 购物车下单 → 支付 → 发货/物流 → 确认收货 → 售后申请/审核 → 评价审核 → 改密 → Agent 日志 → 后台统计 |
| `IntentServiceTest` | 6 | 意图规则识别与纠偏 |
| `FieldValidatorTest` | 5 | 价格 / 库存 / 属性一致性校验与绝对化表述拦截 |
| `PromptServiceTest` | 2 | Prompt 模板渲染与恢复默认 |
| `SlotNumberTest` | 2 | 槽位预算数字解析（"300以内""300-500""三千"等） |

测试使用 H2 内存库和真实种子商品，不依赖外部服务与大模型。

> 构建说明：在受限环境中 Vite 构建可能报 `spawn EPERM`，把 `TEMP` / `TMP` 指向工作区目录并给足权限即可；正常开发环境不需要。

---

## 11. 部署

当前线上地址：<https://emt-smart-mall.pages.dev>（自定义域名 <https://20838639.xyz>）

架构：**前端静态托管 + 后端隧道回源**

```
浏览器
  ├─ 静态资源 ──→ Cloudflare Pages（前端 dist）
  └─ /api、/ws ─→ api.20838639.xyz（Cloudflare Tunnel）─→ 本地 localhost:8080（Spring Boot）
```

关键配置：

| 位置 | 配置 | 说明 |
| --- | --- | --- |
| `frontend/.env.production` | `VITE_API_BASE=https://api.20838639.xyz/api` | 生产环境接口地址 |
| `application.yml` | `server.port: ${PORT:8080}` | 平台可注入端口 |
| `application.yml` | `app.cors.allowed-origins: ${CORS_ORIGINS:...}` | 放行 Pages 域名与自定义域名 |
| `application.yml` | `llm.api-key: ${DEEPSEEK_API_KEY:}` | 大模型 Key 仅走环境变量 |
| `application.yml` | `app.upload.dir: ${UPLOAD_DIR:G:/EMT/backend/uploads}` | 上传目录用绝对路径，避免换启动方式丢图 |

> **注意**：Cloudflare Pages 的预览域名（`*.emt-smart-mall.pages.dev`）不在 CORS 白名单内，演示请使用不带前缀的主域名。

---

## 12. 边界说明

- 支付为模拟支付，不接入真实支付渠道
- 不对接真实电商 API，商品数据为演示数据；数据分析页展示的历史订单为构造的演示数据，页面上有来源说明
- LLM 输出存在不确定性，系统通过结构化输出与字段校验降低幻觉，但不承诺 100% 准确
- 场景搭配只支持 5 个预设场景，超出范围的描述会退化为普通检索
- 未做并发压测；超时关闭订单等定时任务在多实例部署下会重复执行，单机部署不受影响
- 不包含语音、图片搜索、真实物流

---

## 13. 后续可扩展

- **意图识别本地化**：用微调小模型替代外部 API 做意图分类，降低延迟与外部依赖
- **评测集扩充**：从真实对话日志采样、人工标注，做真正的离线评估
- **自由场景归一化**：用模型把用户自由描述映射到场景或品类，突破预设场景限制
- **语义召回**：引入向量检索与关键词检索做对比实验
- Redis 缓存会话与热点商品
- 真实支付渠道与优惠券体系
- 多实例部署下的分布式定时任务与分布式锁
- 推荐相关性的人工评分体系与离线指标（NDCG 等）