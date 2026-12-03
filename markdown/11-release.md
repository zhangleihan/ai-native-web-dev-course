# 数据库迁移与版本回退

给案例库增加一个「摘要」字段，既要改程序，也要改数据库。假如新版网页上线后出了问题，旧版程序还能使用已经改过的数据库吗？先用新旧程序各自需要的字段判断，再安排更新顺序。

## 1. 先排出上线顺序

设想 V1 只读写标题，V2 还要读写摘要。在原有结构 `001` 上增加一个可空的 `summary_note` 列，称为 `002`。

| 应用与数据库 | 会发生什么？ |
|---|---|
| V1 + 001 | 正常读写标题，用作发布前基线 |
| V2 + 001 | 读取摘要出错，因为这一列还不存在 |
| V1 + 002 | 仍可读写标题 |
| V2 + 002 | 可以读取旧记录，旧记录最初没有摘要，之后可补写 |

先加列，确认 V1 仍能工作，再启动 V2 并检查读写。如果 V2 出问题，可以尝试用 V1 继续访问这份数据库。直接删掉 V1 需要的列，就失去了这个条件。要移除旧列，先让正在运行的代码与需要保留的数据完成迁移，再单独处理删列。 [PostgreSQL 修改表结构](https://www.postgresql.org/docs/17/ddl-alter.html)

## 2. 演练新旧版本访问同一条数据

本例用 PGlite 建一张内存表，`readV1` 和 `readV2` 代表两版程序读取案例的 SQL。使用 Node.js 20.18 或更新的兼容版本，从课程根目录进入 `labs/course-lab`。首次运行先执行 `npm ci --ignore-scripts`，然后将下列示例保存为 `practice-migration.mjs`。

```javascript
import assert from 'node:assert/strict';
import { PGlite } from '@electric-sql/pglite';

const db = new PGlite();
const caseId = 1;
const readV1 = async () => (await db.query(
  'SELECT title FROM cases WHERE id=$1', [caseId]
)).rows[0];
const readV2 = async () => (await db.query(
  'SELECT title, summary_note FROM cases WHERE id=$1', [caseId]
)).rows[0];

try {
  await db.exec('CREATE TABLE cases (id integer PRIMARY KEY, title text NOT NULL)');
  await db.query('INSERT INTO cases VALUES ($1,$2)', [caseId, '链路中断']);
  assert.deepEqual(await readV1(), { title: '链路中断' });
  await assert.rejects(readV2, { code: '42703' });
  console.log('迁移前：V1 能读取，V2 缺少摘要列');

  await db.exec('ALTER TABLE cases ADD COLUMN summary_note text');
  assert.deepEqual(await readV1(), { title: '链路中断' });
  assert.deepEqual(await readV2(), { title: '链路中断', summary_note: null });
  await db.query('UPDATE cases SET summary_note=$1 WHERE id=$2', ['已记录影响范围', caseId]);
  assert.equal((await readV2()).summary_note, '已记录影响范围');

  await db.query('UPDATE cases SET title=$1 WHERE id=$2', ['链路中断复盘', caseId]);
  assert.deepEqual(await readV2(), {
    title: '链路中断复盘',
    summary_note: '已记录影响范围'
  });
  console.log('迁移后：新旧语句都能工作，旧版更新标题保留了摘要');
} finally {
  await db.close();
}
```

```bash
node practice-migration.mjs
```

迁移前，V2 的查询报 `42703`，表示列不存在。迁移后，先由 V2 填摘要，再用 V1 的写法改标题。最后确认摘要仍在，说明旧版的这一项写操作可以在新结构中使用。这是在内存中演练 SQL。案例库当前实际执行的是初始迁移 `001`，项目要上线 `002` 时还需接入迁移与版本登记，并验证实际 API。 [PostgreSQL 错误码表](https://www.postgresql.org/docs/17/errcodes-appendix.html)、[案例库初始迁移](labs/course-lab/sql/001_initial.sql)

## 3. 留下回退时能用的信息

| 发布前记录什么？ | 回退时用来核对什么？ |
|---|---|
| 源码提交和实际镜像标识 | 要启动哪一版应用 |
| 存储模式、公开访问地址和数据库服务名 | 应用是否连到了期望的环境 |
| `schema_migrations` 中登记的版本 | 旧应用能否访问当前结构 |
| 一条案例的编号和读写结果 | 恢复后关键操作是否可用 |

课堂的 Compose 服务在运行时，可在 `labs/course-lab` 用第一条命令取得 Web 容器编号，将它填入第二条命令的引号。第三条查看数据库实际登记的迁移。

```bash
docker compose ps -q web
docker inspect --type container --format '{{.Image}}' '填入 Web 容器编号'
docker compose exec -T db psql -U case_lab -d case_lab -c 'SELECT version FROM schema_migrations ORDER BY version'
```

切换应用镜像前，先在隔离环境验证旧版能读写当前结构。若结构已经和旧版不兼容，先保留现有数据，再评估能否修正新版，或用已验证的备份恢复到独立库。恢复数据库会影响恢复点之后的写入，要先查明哪些记录需要保留。 [Docker inspect](https://docs.docker.com/reference/cli/docker/inspect/)、[Compose exec](https://docs.docker.com/reference/cli/docker/compose/exec/)、[PostgreSQL 备份与恢复](https://www.postgresql.org/docs/17/backup.html)

<details><summary>为什么先加可空列，再上线读取摘要的程序？</summary><p>旧版可以继续访问原字段，旧记录的摘要暂时为空。列准备好后，新版才能访问它。通过本节的兼容性检查后，才有依据考虑切回旧版。</p></details>
