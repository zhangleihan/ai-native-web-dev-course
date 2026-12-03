# 工具调用与运行框架

## 1. 从一个工具请求读起

打开案例库的[服务端实现](labs/course-lab/server/ai.mjs)，找到 `mockPlanner`。它的第一轮返回工具名 `search_cases` 和当前案例编号。这里的 `search_cases` 只读取本次选中的一条记录，用途和边界都可从代码中看出来。

```text
模型建议：读取这次选中的案例
工具请求：search_cases({ caseId: 本次案例编号 })
程序检查：工具名在允许列表中，caseId 等于本次运行的案例编号
程序执行：从存储读取案例，记录读到了什么
```

服务端先信任由登录会话确认的用户，再核对当前运行的范围。模型返回的是输入，工具返回的材料也是数据。案例内容可以作为下一步判断的依据，但工具返回的文字不会变更用户角色或审批规则。

## 2. 每一轮都要有退出条件

在需要由模型选择下一步的任务中，一次交互可以包括多轮。下面是设计草图。箭头表示数据如何传递，预算的具体数值要结合任务确定。

```text
模型返回回答或工具请求
  ├─ 回答已完成 → 保存结果，退出
  ├─ 工具请求无效或未获授权 → 记录原因，按规则停止或返回错误
  ├─ 写操作需审批 → 保存已核对的提案，暂停
  └─ 允许执行的只读请求 → 执行，返回结果，进行下一轮
始终检查最大轮数、耗时与费用预算，达到上限就停止。
```

实际课程代码中的 `prepareRun` 用 `for` 限制轮数，默认最多五轮。遇到写工具即保存提案并返回。若一直读而没到终点，会保存 `FAILED` 与 `STEP_LIMIT`，随后可在运行记录中查询。课堂的固定规划器按轮数返回结果，接真实模型时还需要加入工具结果回传、超时和费用限制。斯坦福 CS 329Z 作业用预设模型回复先验证工具交互，再把真实模型调用另行评估。 [CS 329Z Assignment 1：测试与运行预算](https://github.com/cs329z/assignment1-harness#tests)

## 3. 批准时用哪一份数据

沿着[接口](labs/course-lab/server/app.mjs)的 `POST /api/runs/:id/decision` 看下去。浏览器提交的是决定，即 `approve` 或 `reject`。被批准的工具、案例和标题从服务端保存的提案读取。存储层重新检查审批人角色和运行状态，避免下一次请求改变本次审批的内容。

| 要检查的事 | 在哪里读代码 |
|---|---|
| 谁能批准，状态能不能转换 | [存储层](labs/course-lab/server/memory-store.mjs)的 `decide` 与[状态规则](labs/course-lab/server/domain.mjs)的 `decisionFor` |
| 一个运行如何只对应一张工单 | [SQL 表结构](labs/course-lab/sql/001_initial.sql)对 `work_orders.run_id` 的唯一约束 |
| 审批记录、工单和运行状态能否一同写入 | [PostgreSQL 存储](labs/course-lab/server/pg-store.mjs)里的事务 |

单进程内存实现顺序完成这些更新。PostgreSQL 路线通过锁定该运行、事务与约束保证一致性。课堂的 SQL 测试使用 PGlite，覆盖事务及顺序重复批准。线上若有多个服务实例，需对实际数据库单独验证并发情况。

如果项目使用 SSE 展示轨迹，页面可以分别记录「读取案例」「等待审批」和「建单成功」。订阅到期也会收到 `done`，所以最终结果以最新运行状态和记录为准。 [第9讲实时状态](#/part/9)

## 4. MCP 在哪一层

可先把三个接口放在一张表里，它们面对的对象不同。

| 接口 | 谁用它，本课怎样对照 |
|---|---|
| Web 请求 | 浏览器通过 `POST /api/runs` 发起一条运行 |
| 函数调用 | 模型按照工具描述提出 `search_cases` 和参数，应用负责调用对应逻辑 |
| MCP（Model Context Protocol） | 支持 MCP 的应用可用通用协议发现别的服务提供的工具，并发出调用请求 |

如果把当前案例查询接成 MCP 工具，提供工具的一方用 `tools/list` 让调用方看到工具名、用途和参数规则。调用方可用 `tools/call` 请求执行。案例访问权限仍由提供工具和发起调用的应用按实际身份来检查。课堂实验使用本地 JavaScript 函数，这里只画出协议对照。 [Stanford CS 329Z 工具讲义，幻灯片 49–55](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf) · [MCP 工具规范，课程阅读版本](https://modelcontextprotocol.io/specification/2025-06-18/server/tools)

<details><summary>用一行话解释等待审批时系统留下了什么。</summary><p>服务端保存了一条归属于发起者的运行记录，以及与该运行绑定的工具名、案例编号和标题，等待有权限的人决定是否执行。</p></details>
