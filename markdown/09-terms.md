# 术语速查

沿着课堂里的六步任务查词。想看浏览器收到的原始文本，打开[报文与接口](#/part/9/d)。想对照进度条和日志，回到[课堂练习](#/part/9/b)。

## 页面怎样得到更新

| 术语 | 在本课中怎样理解 |
|---|---|
| 实时更新（Real-time updates） | 任务进行时，页面能及时显示变化。允许多少延迟由业务决定 |
| 短轮询（Short polling） | 页面每隔一段时间发起一次查询。两次查询之间发生的多步变化，可能只看到最后一步 |
| 长轮询（Long polling） | 服务端把请求留到有更新或等待超时再返回。页面收到响应后，再发一次请求 |
| 流式响应（Streaming response） | 服务端在响应尚未结束时继续写入内容，客户端可以边收边处理 |
| SSE（Server-Sent Events，服务器发送事件） | 用 HTTP 流式响应向页面发送文本事件，响应类型是 `text/event-stream` |
| `EventSource` | 浏览器接收 SSE 的接口。它解析报文、交给相应的监听器，并在适合时尝试重连 |
| WebSocket | 客户端和服务器建立连接后，都可以主动发消息，适合较频繁的双向交互 |

**订阅**是客户端打开并读取某个事件来源。本例的订阅对应一次 GET 的事件流响应，可能结束后再次建立。创建任务的 POST 和订阅事件的 GET 各有用途。这个 SSE 通道从服务器向页面传事件，页面仍可另发 POST 取消任务。 [RFC 6202](https://www.rfc-editor.org/rfc/rfc6202.html) · [WHATWG SSE](https://html.spec.whatwg.org/dev/server-sent-events.html) · [RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html)

## 进度、日志和连接怎么看

| 术语 | 六步任务中的例子 |
|---|---|
| 任务（Task） | 服务器执行的一份工作，创建以后用固定编号查找 |
| 业务状态（Task status） | 任务正在执行、已完成、已失败或已取消。后三种属于**终态** |
| 连接状态（Connection state） | 页面当前正在连接、接收、重连或已停止，与服务器实际做到哪一步分别查看 |
| 快照（Snapshot） | 一次查询返回的当前情况。第 4 步完成时，快照可包含 `step: 4` 和 `seq: 5` |
| 事件（Event） | 一次已发生的变化，比如 #2 表示第 1 步完成。编号还会分给开始和结束，所以与步数不同 |
| 事件历史（Event history） | 服务端保存的一组变化记录，本实验每个任务只保留最近 6 条 |
| 游标（Cursor） | 读到了哪里。日志停在 #2 时，已处理位置就是 2，从其后继续收 |

任务编号标识哪一项任务。在 SSE 报文里，行首的 `id: 2` 是事件编号，JSON 内容中的 `id` 仍是任务编号。本课在同一个任务内比较事件编号，用来确定顺序和去重。

## 读一条 SSE 消息

| 看到什么 | 用来做什么 |
|---|---|
| `event: progress` | 告诉浏览器把消息交给哪种事件的监听器 |
| `data:` | 携带消息文本。本实验在文本里放 JSON，页面拿到后再解析 |
| 空行 | 结束当前事件。一次网络读取可能只含半条事件，也可能包含多条，浏览器按格式识别 |
| `Last-Event-ID` | 原生 EventSource 自动重连时用的请求头，传回它最后记录的事件编号 |
| `after` | 本实验的查询参数。主动停止以后，页面新开订阅时用它填写自己的游标 |
| `reset`、`done` | 本实验约定的消息类型。前者让页面以最新快照为起点继续，后者通知页面结束本次订阅 |

自动重连时，浏览器有已记录的事件编号才会送 `Last-Event-ID`。本实验收到头时优先使用它。头和查询参数都只是告诉服务器位置，能补回哪些事件还取决于服务器保留的历史。 [WHATWG EventSource 与事件格式](https://html.spec.whatwg.org/dev/server-sent-events.html) · [在 React 中订阅](#/part/9/e)

## 三个常见的部署词

| 术语 | 在传输中怎样起作用 |
|---|---|
| 心跳（Heartbeat） | 长时间无新进度时，服务端可以定期发一条注释让连接持续有流量。这个注释不会让进度条前进一步 |
| 缓冲（Buffering） | 数据先暂存，之后再发送。若代理攒了一批数据才转发，页面可能在最后一次看到多步进度 |
| 背压（Backpressure） | 写得比下游接收快时，先暂停后续写入，等缓冲区腾出空间再继续。在这个 Node.js 实验里，`res.write()` 返回 `false` 时等待 `drain` |

停掉订阅只结束当前的读取。需要停止工作时，页面向服务器发取消请求，再查看任务状态。部署排查见[断线恢复与取消](#/part/9/f)。 [WHATWG SSE 注释](https://html.spec.whatwg.org/dev/server-sent-events.html) · [Node.js HTTP 响应写入](https://nodejs.org/download/release/v20.18.0/docs/api/http.html#responsewritechunk-encoding-callback)

<details><summary>第 4 步完成、快照序号是 5、日志只到 #2。这三个数分别代表什么？</summary><p>4 是完成的步数，5 是当前快照对应的最新事件位置，2 是页面已处理的事件位置。剩余日志从 #2 之后继续收。</p></details>
