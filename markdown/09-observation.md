# 轮询与 SSE 对照

同一条任务执行了六步。一个页面每隔一段时间查一次进度，另一个页面每接到一条事件就更新一次。任务完成后，两个页面看到的结果一样，过程中记录的步数却可能不同。

## 1. 先想一想会看到什么

轮询一次，得到查询时的快照。如果第一次查到第 2 步、下一次已到第 5 步，前端只知道两次读取时的状态。SSE 在同一个响应中送来每一步的变化，有连续的事件可以记录。网络断开以后能补多少条，还取决于服务器保留了多少历史。

本节用同一个任务编号做对照，让两边看到同一份服务端状态。不同之处只有读取方式。

## 2. 运行两种观察方式

使用 Node.js 20.18 或更新的兼容版本。从课程根目录进入实验。装过依赖时，可跳过安装。

```bash
cd labs/realtime-basics
npm ci --ignore-scripts
```

在实验目录新建 `compare-progress.mjs`，保存以下代码。它调用实验的测试助手，自行启动一个本机服务。每步约 150 毫秒，历史保留 8 条，可以接收完整任务过程。保存后运行 `node compare-progress.mjs`。

```javascript
import assert from 'node:assert/strict';
import { setTimeout as delay } from 'node:timers/promises';
import { collect, fixture } from './scripts/http-client.mjs';

const pollIntervalMs = 425;
const f = await fixture({ intervalMs: 150, historyLimit: 8 });

async function poll(path, signal) {
  const samples = [];
  while (true) {
    const { status, data } = await f.json(path, { signal });
    assert.equal(status, 200);
    samples.push({ step: data.step, seq: data.seq, status: data.status });
    if (data.status !== 'RUNNING') return samples;
    await delay(pollIntervalMs, undefined, { signal });
  }
}

async function subscribe(path, signal) {
  const response = await fetch(f.base + '/api' + path + '/events', { signal });
  return collect(response);
}

try {
  const task = await f.create('normal');
  const path = '/tasks/' + task.id;
  const signal = AbortSignal.timeout(5000);
  const [samples, events] = await Promise.all([poll(path, signal), subscribe(path, signal)]);
  const progress = events.filter(event => event.type === 'progress');
  const lastSample = samples.at(-1);
  const lastEvent = events.at(-1);
  assert.deepEqual(progress.map(event => event.data.step), [1, 2, 3, 4, 5, 6]);
  assert.equal(lastEvent?.type, 'done');
  assert.equal(lastSample.status, 'COMPLETED');
  assert.equal(lastSample.status, lastEvent.data.status);
  assert.equal(lastSample.seq, lastEvent.data.seq);
  console.table(samples);
  console.log('SSE 进度事件编号', progress.map(event => event.id).join(', '));
  console.log('进度 GET 次数', { 轮询: samples.length, SSE: 1 });
} finally {
  await f.close();
}
```

`poll` 读取一个快照，等一段时间才继续发下一次查询。`subscribe` 则打开一次响应流，等服务端关闭时获得完整事件列表。两个函数里的请求都带着同一任务编号。脚本最后检查双方看到的状态及序号是否一致。[Node.js 定时器 Promise](https://nodejs.org/download/release/v20.18.0/docs/api/timers.html#timers-promises-api)

## 3. 调整轮询间隔

按默认的 425 毫秒运行一次，再将 `pollIntervalMs` 改为 80 和 1200 各跑一次。观察三个值。

- **看到的步数。** 轮询可能显示 `0 → 2 → 5 → 6`，也可能重复看到同一步。间隔越长，越容易跳过中间变化。具体采样点受定时器和请求时机影响。
- **进度事件。** 正常完成的 SSE 流中，第 1 至第 6 步各有一条消息，编号为 #2 至 #7。两边最终读到 `COMPLETED`，序号为 8。
- **进度请求数。** SSE 一次 GET 持续接收。轮询的查询次数随间隔改变。双方共用的创建任务请求另计。

| 轮询间隔 | 轮询 GET 次数 | 轮询看到的步数 | SSE 进度事件数 |
|---|---:|---|---:|
| 425 毫秒 | 记录实测 | 记录实测 | 6 |
| 80 毫秒 | 记录实测 | 记录实测 | 6 |
| 1200 毫秒 | 记录实测 | 记录实测 | 6 |

## 4. 回到自己的页面

导入结束后只需要显示报告时，先试试轮询。等读到终态就停止，离开页面时也要清理未结束的查询。需要逐条展示进度或运行轨迹时，SSE 更合适。要验证事件顺序、重连和历史缺口，可沿[断线恢复与取消](#/part/9/f)做一次对照。

这次实验比较的是读取方式。在实际部署时，再核对连接持续多久、同时有多少连接、代理是否会缓冲响应。协议细节参见 [WHATWG SSE 规范](https://html.spec.whatwg.org/multipage/server-sent-events.html)。

<details><summary>轮询输出没有第 3 步，能断定这一步没有运行吗？</summary><p>不能。第 3 步可能发生在两次查询之间。若要确认具体过程，可检查任务结果或服务端保留的历史。</p></details>
