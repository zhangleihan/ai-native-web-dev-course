# SSE 报文与接口

浏览器打开 `/api/tasks/:id/events` 后，服务器怎样让一条进度记录出现在网页上？先读一条实际报文，再看 Express 写出它的过程。实验的启动方法见[课堂练习](#/part/9/b)。页面与 API 都由同一个本机 Express 服务提供。

## 1. 读懂一条进度事件

先看响应头中的 `Content-Type: text/event-stream`。浏览器据此把响应体当作事件流来读。同一次响应可以传来多条事件。下面是第 1 步完成后的报文片段，T1 代替实际任务编号，JSON 仅保留相关字段。

```text
id: 2
event: progress
data: {"id":"T1","seq":2,"step":1,"total":6,"status":"RUNNING"}

```

从上往下看，行首的 `id: 2` 是事件编号，`event: progress` 表示这是一条进度事件。浏览器收到空行时会派发这条事件。监听回调得到的 `event.data` 是文本，解析后可读到 `step: 1`。同一个 JSON 里还有任务编号 `id: "T1"` 和事件位置 `seq: 2`。任务编号用于找任务，事件位置用于在该任务的历史中定位。

| 报文字段 | 浏览器怎样处理 |
|---|---|
| `data:` | 作为消息内容。多行按协议规则拼接后一起交给监听器 |
| `event:` | 选择要触发的监听器。自定义类型 `progress` 用 `addEventListener` 监听 |
| `id:` | 记录最近的事件编号，可在自动重连时通过 `Last-Event-ID` 回传 |
| `retry:` | 提示自动重连的等待时间，单位为毫秒 |
| 以冒号开头的行 | 作为注释略过，服务器可用它定期维持连接 |

SSE 报文用 UTF-8 文本。把 `id:`、`event:` 和 `data:` 这些行与随后的空行连起来读，才是一条完整的消息。本实验用正整数作为事件编号。SSE 规范还允许符合规则的字符串编号。网络读取的一个字节块有时只含半条事件，有时会包含多条，一个汉字的 UTF-8 字节也可能分在不同块里。浏览器的 `EventSource` 已处理解码和报文边界。使用 `fetch` 手动读流时，要保留未读完的尾部，再从完整事件中提取 `data:`。[WHATWG SSE 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)

## 2. 把四个请求放回同一个任务

| 请求 | 何时发 | 返回什么 |
|---|---|---|
| POST /api/tasks | 用户创建任务 | 201，初始快照与新的任务编号 |
| GET /api/tasks/:id | 想知道当前进度 | 200，当前快照 |
| GET /api/tasks/:id/events | 想持续接收或补收事件 | 200，持续返回事件 |
| POST /api/tasks/:id/cancel | 用户明确要求取消 | 200，取消后或已经结束的当前状态 |

创建请求的 `scenario` 可为 `normal` 或 `fail`。订阅从 `after` 查询参数或 `Last-Event-ID` 请求头指定的位置继续。任务编号不存在时返回 404，事件位置无效时返回 400，任务数量达到 20 时，创建请求返回 429。位置要在发送 SSE 响应头之前检查，才能正常返回 JSON 错误。

网页实验运行时，也可在另一个终端观察接口。先发创建请求，再把返回的编号填到第二段命令。

```bash
curl -i -X POST http://127.0.0.1:3009/api/tasks \
  -H 'Content-Type: application/json' \
  -d '{"scenario":"normal"}'
```

```bash
task_id='替换为刚返回的任务id'
curl -N "http://127.0.0.1:3009/api/tasks/$task_id/events"
```

`curl -N` 关闭命令行工具自身的输出缓冲。若复制编号时任务已走完，较早事件可能已被淘汰，收到 `reset` 表示服务器用当前快照恢复了观察。需要稳定看到完整过程时，可使用网页或运行 `npm run demo`。

## 3. Express 怎样把事件送出去

完整路由见 `server/app.mjs`。下面摘录响应头和单条事件的写法。

```javascript
res.set({
  'Content-Type': 'text/event-stream; charset=utf-8',
  'Cache-Control': 'no-cache, no-transform',
  'X-Accel-Buffering': 'no'
});
res.flushHeaders();
res.write('retry: 1000\n\n');
res.write(`id: ${event.id}\nevent: ${event.type}\ndata: ${JSON.stringify(event.data)}\n\n`);
```

`flushHeaders()` 先发出响应头，使浏览器尽早进入接收状态。之后每次 `write()` 把事件写入同一次响应。消息由 `JSON.stringify` 处理，数据里的换行会被转义，不会变成报文中的新字段。部分代理可识别 `X-Accel-Buffering`，实际效果取决于配置。

`server/tasks.mjs` 负责推进业务任务和保存最近事件。`server/app.mjs` 为每位观察者定期查看是否有新事件，并清理结束的订阅。停止一个观察连接以后，任务的计时器仍在运行。生产系统也可以在有新事件时通知订阅者，省去频繁检查。页面怎样管理订阅见[在 React 中订阅](#/part/9/e)。

## 4. 认识实验里的五种消息

| 消息 | 携带编号 | 收到后怎样处理 |
|---|---|---|
| `state` | 有 | 更新并记录任务开始、完成、失败或取消 |
| `progress` | 有 | 更新进度并追加一条日志 |
| `snapshot` | 无 | 同步任务当前状态 |
| `reset` | 有 | 历史不够时，用快照恢复状态并设置新的起点 |
| `done` | 无 | 读取最终状态并调用 `close()` 结束订阅 |

正常任务的最后一步同时产生「第 6 步完成」#7 和「任务完成」#8。第 3 步失败时，#1 记录开始，#2 和 #3 记录两步成功，#4 记录 `FAILED`。此时 `step=3` 记录失败发生在哪一步。表里的消息名称是本实验定义的。浏览器会派发 `done`，页面代码负责关闭连接。

本实验只绑定本机回环地址，用于学习传输与任务状态。接入综合案例库时，需要在各个任务接口保留会话、请求保护和资源授权。可回看[第8讲](#/part/8)。相关名词可查[术语速查](#/part/9/h)。

## 检查点

<details><summary>为什么监听 onmessage 时看不到 progress？</summary><p>报文用 event: progress 指定了自定义类型。要注册对应监听器，并确认服务器在报文末尾写入了空行。</p></details>
