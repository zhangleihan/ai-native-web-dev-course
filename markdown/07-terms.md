# 第7讲术语：请求、异步与跨源访问

先掌握CORS、源、请求与响应，再结合实际页面理解异步和状态。英文缩写只是定位概念的入口，不要求脱离案例背诵。

## 1. CORS：允许哪些页面读取跨源响应

**CORS**全称**Cross-Origin Resource Sharing**，中文为**跨源资源共享**，也常被称作“跨域资源共享”。缩写顺序是C-O-R-S。它是一种基于HTTP响应头的机制：服务器表明允许的来源与条件，浏览器据此决定是否允许页面脚本读取跨源响应。[MDN CORS](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Guides/CORS)

在本讲HTTP页面中，**Origin（源）**由协议、主机和端口共同确定。例如：

```text
http://127.0.0.1:3031
│      │         └─ 端口
│      └─────────── 主机
└────────────────── 协议
```

页面3031直接读取API3030，端口不同，所以跨源；页面先读取自己的/api，再由3031服务转发3030，对浏览器而言仍是同源入口。路径不同不一定跨源，端口不同则可能跨源。[MDN Origin](https://developer.mozilla.org/en-US/docs/Glossary/Origin)

CORS不是“后端是否有这个接口”，也不是“当前用户有没有权限”。公开接口可能已经收到请求并返回200，但浏览器仍不允许脚本读取；curl或Node不以同样方式执行浏览器的读取限制，因此它们能读到数据不能替代浏览器验证。

## 2. 读懂一次预检

**Preflight（预检请求）**是浏览器在某些跨源请求前发出的OPTIONS请求，用来询问服务器是否允许即将使用的方法和请求头。本例的JSON POST通常需要预检；不是所有POST或GET都具有相同的预检条件。

```text
3031页面准备向3030发送JSON POST
  → OPTIONS：这个来源能使用POST和Content-Type吗？
  ← 服务器返回允许的来源、方法和头部
  → 满足条件后再发送实际POST
```

| 名称 | 含义 | 本课观察点 |
|---|---|---|
| Origin请求头 | 浏览器声明发起页面的源 | 不等于目标API的URL |
| Access-Control-Allow-Origin | 服务器允许读取的源 | 可对应http://127.0.0.1:3031 |
| Access-Control-Allow-Methods | 预检中允许的方法 | POST不等于OPTIONS；二者不是两次业务创建 |
| Access-Control-Allow-Headers | 预检中允许的请求头 | Content-Type、实验用X-Lab-Scenario |
| Access-Control-Expose-Headers | 额外允许脚本读取的响应头 | 本例公开X-Request-Id，便于查日志 |

以上是名称解释，不是一套随处照抄的配置。CORS不代替认证或CSRF防护，no-cors也不是让JSON接口变得可读的修复方案。完整操作见[跨源联调教程](#/part/7/f)。

## 3. 请求与数据的基本术语

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| API，Application Programming Interface | 应用程序接口，程序之间调用能力的约定 | GET /api/cases是HTTP API的一项操作 |
| HTTP，Hypertext Transfer Protocol | 超文本传输协议，约定请求/响应等通信语义 | 方法、状态码、头部与响应体 |
| URL，Uniform Resource Locator | 统一资源定位符，表示资源地址 | 包含协议、主机、端口、路径及查询等部分 |
| request / response，请求/响应 | 客户端发出的调用及服务器的回答 | POST提交草稿，201返回新案例 |
| header / body，头部/消息体 | 说明通信要求的元数据，以及实际传输的内容 | Content-Type与JSON案例对象 |
| Content-Type | 发送内容的媒体类型 | application/json；不等同于Accept |
| Accept | 调用者期望接收的内容类型 | 本例期望JSON，不保证服务器一定按预期返回 |
| JSON，JavaScript Object Notation | 基于文本的数据交换格式 | 是传输文本，不是可直接执行的JavaScript对象代码 |
| query parameter，查询参数 | URL问号后的参数 | kw=链路、offset=0、limit=2 |
| contract，接口契约 | 输入、输出、错误和行为的共同约定 | 列表含items与total，创建成功返回201 |
| schema，数据结构描述 | 说明字段、类型与约束 | JSON Schema；不同于数据库中的命名空间schema |
| DTO，Data Transfer Object | 数据传输对象，表达接口间传递的数据 | 返回公开案例字段，不必把整行内部列直接发送 |
| serialization，序列化 | 把内存数据转为传输或保存格式 | JSON.stringify把对象转成JSON文本 |

## 4. 异步与React中的术语

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| fetch | 发起网络请求的Web API | 返回Promise；收到404不一定自动reject |
| Promise | 表达一个异步操作未来结果的对象 | pending等待、fulfilled兑现、rejected拒绝；不是新线程 |
| async / await | 编写和等待异步结果的语言语法 | 等待读取响应，不等于自动并行或保证成功 |
| Effect / useEffect | Effect是与外部系统同步的逻辑，useEffect是声明它的React Hook | 筛选变化时读取API，清理失效请求 |
| state，状态 | React保存并用于渲染的数据 | 当前筛选、列表结果或表单草稿 |
| ref / useRef | 保存跨渲染可读取的引用值，改变它本身不触发重绘 | 保存当前请求控制器或代次对象 |
| lifecycle，生命周期 | 从建立、更新到结束的阶段 | 请求发送、返回或取消；组件卸载时清理 |
| race condition，竞态条件 | 结果受到异步完成次序影响的问题 | 慢的旧查询返回后覆盖快的新查询 |
| debounce，防抖 | 等输入安静一段时间后再执行，减少频繁触发 | 搜索停止输入后再查询；不代替竞态保护 |
| AbortController | 发出中止信号的控制器 | 取消失效fetch；不会自动撤销服务端写入 |
| timeout，超时 | 客户端等待期限已到 | 本例本地等待超时不等于服务器返回HTTP408 |

Effect常译“副作用”，本讲强调它的外部同步职责；不是任何逻辑都应放进useEffect。用户点击“创建”属于事件处理，不能因组件再次渲染就自动重复提交。进一步解释见[React联调](#/part/7/e)。

## 5. 联调、恢复与字符计数

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| proxy，代理 | 由一个服务代客户端转发请求 | 3031转发/api到3030；不是让浏览器关闭安全规则 |
| credentials，凭据 | 用于身份相关访问的信息或机制 | fetch的credentials选项影响Cookie等凭据的携带 |
| Cookie | 浏览器按规则存储并随匹配请求发送的数据机制 | 不等于已认证身份，需结合服务端会话验证 |
| requestId，请求编号 | 用于把响应和日志对应的标识 | X-Request-Id不是案例id，也不是登录口令 |
| idempotency，幂等性 | 重复同一操作的预期业务效果与执行一次相同 | 删除后仍不存在；返回状态码不必完全相同 |
| optimistic update，乐观更新 | 先更新界面，假设服务器随后成功 | 失败还需回滚；不等于已保存到数据库 |
| runtime validation，运行时校验 | 程序实际执行时检查收到的值 | 检查items确实为数组，不只写TypeScript类型 |
| UTF-16 / code unit | 一种字符编码形式及其16位编码单元 | JavaScript字符串length计编码单元，不总等于人看到的字数 |

例如`'A'.length`为1，`'😀'.length`为2。[MDN String.length](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/String/length)按UTF-16编码单元说明这一行为。字符、编码单元与字节是不同计量单位；浏览器字段限制与后端规则需要明确对应，不能笼统地都叫“字数”。这也解释了第5讲OpenAPI长度约束中的计数说明。

本实验创建操作没有实现服务器端幂等键。禁用按钮能减少当前页面重复点击，却不能把任意POST变成幂等操作；网络错误后仍须核对实际写入结果。

## 6. 用一句话串起概念

“Effect用fetch向API发送请求，Promise表示异步结果；若跨源则由浏览器检查CORS；JSON响应经校验后进入state，再渲染页面。”

这句话描述基本链路，不意味着所有请求都应该由Effect触发。创建表单仍由明确的事件处理函数提交。

<details><summary>页面3031与API3030在同一台电脑上，是否同源？</summary><p>不是。HTTP页面还要比较端口；不同端口构成不同源。</p></details>

<details><summary>发生竞态一定是数据库写坏了吗？</summary><p>不一定。只读查询的旧响应覆盖新结果，也会造成前端竞态，需要检查请求当前性。</p></details>

回到[第7讲主节](#/part/7)。术语核查：2026-11-05；其他机制的指定阅读见[集成资料导读](labs/integration-basics/READING_GUIDE.md)。
