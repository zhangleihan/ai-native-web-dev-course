# 在 React 中订阅

拿到任务编号以后，React 要做两件事。用当前状态画出进度条，并让浏览器继续接收事件。收到新进度会引起重新渲染，任务编号却没有变，因此这时应继续使用原来的连接。

## 1. 用原生 EventSource 观察

先在[实时任务实验](#/part/9/b)创建一条任务。在同一页面打开浏览器控制台，把示例里的占位文字换成实际任务编号。代码只订阅已经存在的任务，收到结束事件时会关闭连接，也可执行 `source.close()` 主动停止。

```javascript
const taskId = '替换为页面上的任务id';
const source = new EventSource(`/api/tasks/${taskId}/events`);
source.addEventListener('progress', event => {
  console.log('事件编号', event.lastEventId, JSON.parse(event.data));
});
source.addEventListener('reset', event => {
  console.log('历史不足，恢复快照', JSON.parse(event.data));
});
source.addEventListener('done', event => {
  console.log('最终业务状态', JSON.parse(event.data).status);
  source.close();
});
source.onerror = () => console.log('连接状态', source.readyState);
```

原生 `EventSource` 通过 GET 订阅。需要先提交参数时，页面用 POST 创建任务，再拿返回的编号做 GET。必须随流请求发送 POST 请求体或自定义请求头时，可使用 [fetch 读取响应流](#/part/9/f)，并自己解析报文和处理断线。[WHATWG EventSource 接口](https://html.spec.whatwg.org/multipage/server-sent-events.html#the-eventsource-interface)

## 2. 用 Effect 管理连接

下面的组件接受一个任务编号。组件显示后，Effect 为这个任务建立连接。切换到别的编号，或离开组件时，清理函数关闭原连接。开发环境启用 Strict Mode 时，React 可能额外运行一次建立与清理，来检查两步是否匹配。[React useEffect](https://react.dev/reference/react/useEffect)

```jsx
import {useEffect, useState} from 'react';

export function TaskStatus({taskId}) {
  const [snapshot, setSnapshot] = useState(null);
  const [connection, setConnection] = useState('连接中');
  useEffect(() => {
    let active = true;
    setSnapshot(null);
    setConnection('连接中');
    const source = new EventSource(`/api/tasks/${taskId}/events`);
    function update(event) {
      if (!active) return;
      try {
        const data = JSON.parse(event.data);
        if (data.id !== taskId) throw new Error('任务编号不匹配');
        setSnapshot(data);
        return true;
      } catch {
        source.close();
        setConnection('事件格式错误，请查询快照');
        return false;
      }
    }
    for (const name of ['state', 'progress', 'snapshot', 'reset']) {
      source.addEventListener(name, update);
    }
    source.onopen = () => {
      if (active) setConnection('已连接');
    };
    source.addEventListener('done', event => {
      const valid = update(event);
      source.close();
      if (active && valid) setConnection('本次订阅结束');
    });
    source.onerror = () => {
      if (active) setConnection(source.readyState === EventSource.CLOSED
        ? '连接已停止，请重试' : '连接中断，正在重连');
    };
    return () => { active = false; source.close(); };
  }, [taskId]);
  return <section>
    <p>连接：{connection}</p>
    <p>业务：{snapshot?.status ?? '尚未同步'}</p>
    <p>步骤：{snapshot ? `${snapshot.step}/${snapshot.total}` : '—'}</p>
  </section>;
}
```

读代码时找三处。依赖数组 `[taskId]` 决定何时重建连接。事件回调解析消息并调用 `setSnapshot`，进度条随后更新。末尾的清理函数确保组件离开后不再接收消息。基础组件演示首次订阅。完整实验还会检查消息字段、处理重复事件，并提供手动恢复按钮。

## 3. 让创建按钮只负责创建

`client/main.jsx` 的按钮处理函数发 POST，取得快照后记下当前任务，交给页面订阅。

```jsx
const task = await request('/tasks', {
  method: 'POST',
  body: JSON.stringify({scenario: 'normal'})
});
setInitial(task);
```

原任务连接中断时，只重新 GET 对应的事件地址。这样刷新订阅不会多建一次任务。看到网络错误时，可以提示用户查快照，先弄清现有任务的状态。

## 4. 把进度和日志分开更新

完整实验的实现位于 `client/stream.js`。页面上要显示的内容放在 state 中，连接回调之间临时保存的值可放在 ref 中。

| 数据 | 存放位置 | 用途 |
|---|---|---|
| 快照、连接说明、日志 | `useState` | 值变化后重新显示在页面上 |
| 已处理到哪个事件 | `cursor` ref | 重连时知道从哪里接着收 |
| 最近一次服务端快照 | `latest` ref | 收到旧事件时知道进度条应保留哪个状态 |
| 查询控制器 | `useRef` | 查询被替换或组件卸载时停止旧请求 |

例如，快照已更新到序号 5、第 4 步完成，事件列表却只到 #2。断线恢复补发 #3 时，把它加进事件列表，进度条仍显示第 4 步。两次比较各有用途。与 `cursor` 比较，决定是否追加日志。与最新快照的序号比较，决定可否更新进度。下方摘录只展示日志追加，完整实现还会检查事件编号与 JSON 中的 `seq` 是否一致。

```javascript
if (seq > cursor.current) {
  cursor.current = seq;
  setRows(old => [...old, {seq, type: kind, message: data.message}].slice(-30));
}
```

函数式的 `setRows` 从当前日志生成新列表，避免回调读到过时的数组。页面和服务端各有历史容量。本例页面最多保存 30 行，服务端默认只保留 6 条历史。

浏览器可能让无编号的消息沿用最近的 `lastEventId`。因此客户端按类型处理，只有 `state` 和 `progress` 是可追加的日志。`reset` 负责重设位置，`snapshot` 和 `done` 负责同步或结束。[WHATWG 事件流解析](https://html.spec.whatwg.org/multipage/server-sent-events.html#interpreting-an-event-stream)

## 5. 自动重连和手动恢复从哪里开始

同一个 `EventSource` 自动重连时，可以通过 `Last-Event-ID` 带上最近收到的编号。主动关闭后再建新的对象时，页面从 `cursor` 读出已处理位置，填到 `?after=4` 之类的查询参数里。如果浏览器提供了重连头，服务器优先用头里的位置。这样原 URL 的 `after=4` 不会覆盖浏览器后来收到的 #6。

`EventSource.readyState` 有三种值。`CONNECTING` 表示正在连接或准备重连，`OPEN` 表示连接打开，`CLOSED` 表示已关闭。触发 `onerror` 后，页面可以用它判断该提示等待重连还是手动恢复。任务做到哪一步，另查快照。 [WHATWG EventSource 接口](https://html.spec.whatwg.org/dev/server-sent-events.html#the-eventsource-interface)本实验在连续三次失败后提示手动恢复，成功连上时重新计数。完整 Hook 只随编号、订阅开关、重试次数或依赖编号的校验函数改变而重建连接。进度和日志一直在变，保持它们与重建连接的条件分开即可。

## 检查点

<details><summary>某同学把 rows 加进订阅 Effect 的依赖。每次收到新日志会发生什么？</summary><p>rows 更新后，Effect 会关闭当前连接并重建。持续新增的日志会带来反复建连。可以用函数式更新追加事件，并将 Effect 依赖设为真正影响订阅地址或开关的值。</p></details>

不熟悉 `Last-Event-ID`、游标或快照时，先查[术语速查](#/part/9/h)。更多实现入口见[实验说明](labs/realtime-basics/README.md)。接着可以观察[断线恢复与取消](#/part/9/f)。
