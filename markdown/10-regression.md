# 验证回滚与重试

管理员批准一个工单提案时，服务要写审批、创建工单，还要更新运行状态。假如创建工单时出了错，界面仍应显示「待审批」，修好后可以重新批准。先写下失败后数据应该是什么样，再把同一组检查留作回归用例。以后改审批代码时，这个用例仍会核对失败与恢复。 [第6讲事务](#/part/6/f)、[术语速查](#/part/10/g)

## 1. 写下三项预期

| 检查什么？ | 批准前 | 建单失败后 | 修复后再次批准 |
|---|---|---|---|
| 运行状态 | `WAITING_APPROVAL` | `WAITING_APPROVAL` | `COMPLETED` |
| 这次运行的审批数 | 0 | 0 | 1 |
| 这次运行的工单数 | 0 | 0 | 1 |

只断言「抛出了错误」，看不出有没有留下半条记录。如果第一次失败时留下了审批，第二次还可能因 `approvals.run_id` 重复而失败。这三个写操作需要在同一个事务中完成。 [PostgreSQL 事务](https://www.postgresql.org/docs/17/tutorial-transactions.html)

## 2. 在事务中安排一次失败

案例库的 `decide()` 加锁读取运行，写入审批，把状态改为 `RUNNING`，再创建工单。存储用例在内存数据库中把测试提案的标题置空，建单时恰好触发数据库的非空约束。主动安排一次可重复的失败叫**故障注入**。用错误码 `23502` 核对失败点，再查询数据，确认前面写入的审批和状态已经回滚。 [存储实现](labs/course-lab/server/pg-store.mjs)、[PostgreSQL 错误码表](https://www.postgresql.org/docs/17/errcodes-appendix.html)

使用 Node.js 20.18 或更新的兼容版本。从课程根目录运行。已经安装依赖时可跳过 `npm ci`。

```bash
cd labs/course-lab
npm ci --ignore-scripts
node --test --test-name-pattern='建单失败回滚' tests/storage.test.mjs
```

预期这个用例通过，其余用例会按名称跳过。测试会用初始 SQL 准备自己的内存数据库。 [已有存储测试](labs/course-lab/tests/storage.test.mjs)、[Node.js 按名称运行用例](https://nodejs.org/download/release/v20.18.0/docs/api/test.html#filtering-tests-by-name)

## 3. 检查修复后能否重试

在练习副本的 `tests/storage.test.mjs` 末尾追加下列代码。它沿用文件中的 `db`、`store`、`alice`、`admin` 和相关导入。这个用例有自己的运行编号，每次都按该编号查记录。

```javascript
test('失败后可重试并只生成一张工单', async () => {
  const item = await store.getCase(ids.caseA);
  const run = await prepareRun({ store, user: alice, item });
  const saveProposal = proposal => db.query(
    'UPDATE runs SET proposal=$1 WHERE id=$2',
    [JSON.stringify(proposal), run.id]
  );
  const approvalsForRun = async () => (await db.query(
    'SELECT run_id FROM approvals WHERE run_id=$1', [run.id]
  )).rows.length;
  const ordersForRun = async () => (await store.listOrders(alice))
    .filter(order => order.runId === run.id).length;

  await saveProposal({ ...run.proposal, title: null });
  await assert.rejects(() => store.decide(run.id, 'approve', admin), {
    code: '23502'
  });
  assert.equal((await store.getRun(run.id)).status, 'WAITING_APPROVAL');
  assert.equal(await approvalsForRun(), 0);
  assert.equal(await ordersForRun(), 0);

  await saveProposal(run.proposal);
  assert.equal((await store.decide(run.id, 'approve', admin)).status, 'COMPLETED');
  await store.decide(run.id, 'approve', admin);
  assert.equal(await approvalsForRun(), 1);
  assert.equal(await ordersForRun(), 1);
});
```

```bash
node --test --test-name-pattern='失败后可重试' tests/storage.test.mjs
```

恢复合法标题后，第一次批准应完成。再提交同一请求，仍应只有一条审批和一张工单。通过后，可以去掉名称筛选，再跑整个文件，看用例是否会相互影响。

## 4. 这些测试覆盖了什么？

上面的内存 PGlite 用例验证了 SQL 约束、事务回滚和顺序重试。要验证浏览器的错误提示，还需从 HTTP 请求和页面观察。要验证两次批准同时到达的结果，可在独立 PostgreSQL 服务中用两个连接同时请求，再数同一次运行产生的工单。 [PGlite API](https://pglite.dev/docs/api)
