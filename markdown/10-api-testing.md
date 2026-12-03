# 写 API 测试

在[正文](#/part/10)中，合法条件查不到数据时，接口应返回 `200` 和空列表。难度参数无效时，应返回 `400` 和错误码。本节把这两条约定写成实际 HTTP 测试。组合筛选留到[课堂练习](#/part/10/b)补上。

## 1. 建立独立的测试服务

使用 Node.js 20.18 或更新的兼容版本。从课程根目录进入案例库，首次运行先安装依赖。

```bash
cd labs/course-lab
npm ci --ignore-scripts
```

在该目录新建 `query-practice.test.mjs`，复制以下代码。`before` 在测试前建立内存存储并填入样本，`listen(0, ...)` 请系统分配一个可用端口。`after` 在测试结束后关闭服务。测试自己分配端口和内存存储，避免依赖已经打开的实验服务。两项用例只读，可以共享这批数据。以后写会修改数据的用例时，在每项开始前准备独立样本，或让清理步骤恢复初始状态。 [夹具与隔离](#/part/10/g) · [Node.js 测试运行器](https://nodejs.org/download/release/v20.18.0/docs/api/test.html)

```javascript
import { after, before, test } from 'node:test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { createApp } from './server/app.mjs';
import { seed } from './server/fixtures.mjs';
import { MemoryStore } from './server/memory-store.mjs';

let server;
let base;

before(async () => {
  const store = new MemoryStore();
  await seed(store, 'classroom-test-password');
  server = createApp({ store }).listen(0, '127.0.0.1');
  await once(server, 'listening');
  base = 'http://127.0.0.1:' + server.address().port;
});

after(async () => {
  if (!server?.listening) return;
  await new Promise((resolve, reject) => {
    server.close(error => error ? reject(error) : resolve());
  });
});

test('合法条件无匹配时返回空列表', async () => {
  const response = await fetch(base + '/api/cases?industry=not-in-fixture');
  assert.equal(response.status, 200);
  assert.deepEqual(await response.json(), { items: [], total: 0 });
});

test('非法难度返回参数错误', async () => {
  const response = await fetch(base + '/api/cases?difficulty=unknown');
  assert.equal(response.status, 400);
  const body = await response.json();
  assert.equal(body.error.code, 'VALIDATION_ERROR');
});
```

## 2. 运行并读结果

```bash
node --test query-practice.test.mjs
```

两个用例都应该通过，测试进程随后结束。读用例时，把 `fetch` 看作执行动作，把 `assert` 看作检查动作。第一次 `await` 等响应，第二次等待 JSON 解析。接口返回 `400` 时，`fetch` 仍会给出响应对象，接下来的断言会核对状态码和错误码。连接失败等网络问题则会在等待响应时抛出异常。

如果测试报告里有 `AssertionError`，先找到失败的断言，读它的实际值和预期值。状态码不同，先核对 URL 和参数。响应体不同，继续看字段和记录。若失败位置在 `fetch` 或 `response.json()`，则先查连接和响应格式，确认请求有没有走到断言。 [Node.js 断言](https://nodejs.org/download/release/v20.18.0/docs/api/assert.html)

## 3. 下一步怎样测试写入？

写请求还需要满足登录和 CSRF 检查。已有测试借助一个小助手完成登录，并保存当前会话所需的值。读这些代码时，先区分登录等准备动作和正在验证的请求。 [案例库 API 测试](labs/course-lab/tests/api.test.mjs)

例如，验证合法输入能创建案例，可检查 `201`、位置响应头以及能否按编号读回结果。验证空标题会被拒绝，需让登录等前置条件先满足，再核对 `400`、错误码和记录是否改变。如果还没到字段校验就收到 `401` 或 `403`，先按错误码排查会话或权限。 [第8讲术语表](#/part/8/h)

记录这次测试运行的范围。本例经过本机 HTTP、Express 和内存存储。SQL 约束与事务回滚由 PGlite 用例验证，真实 PostgreSQL 的连接、迁移和数据保留则要在对应部署环境验证。 [回滚与重试](#/part/10/f)
