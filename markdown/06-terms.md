# 第6讲术语：数据库中的编号、关系与操作

不必先背下所有英文。遇到术语时，先回答“它指什么、在案例库中做什么”，再回到对应代码。这里按本讲的学习顺序解释，不额外增加必做实验。

## 1. UUID：给一条记录一个稳定编号

**UUID**全称**Universally Unique Identifier**，通常译为**通用唯一标识符**。它用128位，也就是16字节表示一个编号。常见文本写法是32个十六进制字符加4个连字符，按8-4-4-4-12分组，共36个字符，例如：

```text
20fbd3ba-7ebc-4c68-9f47-b0dfe55dc31f
```

这是格式示例，不是本实验中必然存在的案例编号。十六进制使用0–9和a–f表示数值。数据库的UUID类型保存编号值，API的JSON则通常以字符串传递它，不能把“128位”误解成“128个字符”。[UUID格式标准](https://www.rfc-editor.org/rfc/rfc9562.html#section-4)、[PostgreSQL UUID类型](https://www.postgresql.org/docs/16/datatype-uuid.html)

本课创建案例时用Node的randomUUID()生成版本4 UUID；它使用随机方式生成，设计上使独立生成时发生碰撞的可能性极低。UUID还有其他版本，不能把所有UUID都当成同一种随机算法。[Node randomUUID](https://nodejs.org/docs/latest-v20.x/api/crypto.html#cryptorandomuuidoptions)

在使用Node的终端中可以观察格式，不需要启动数据库：

```bash
node --input-type=module -e "import {randomUUID} from 'node:crypto'; const id = randomUUID(); console.log(id); console.log(id.length);"
```

预期每次得到一个新编号，文本长度为36。该演示只观察格式，不是通过一次运行证明“绝不重复”。种子数据里的固定UUID是为了让教学样本可复现，不是每次运行都随机产生。

### UUID、主键与权限是三件事

| 概念 | 回答的问题 | 案例库中如何使用 |
|---|---|---|
| UUID | 编号采用什么表示与生成方式？ | id采用UUID类型，API传字符串 |
| 主键PRIMARY KEY | 哪些列唯一识别一行？ | 数据库要求cases.id非空且不重复 |
| 授权Authorization | 谁可以读取或修改这行？ | 服务端另行检查当前用户和资源归属 |

UUID并不自动成为主键，UUID列仍要声明相应约束；知道或猜到一个UUID也不代表有权操作该资源。标题是可修改属性，稳定id才表示“仍是同一条案例”。自增整数也可以作为主键，UUID不是所有系统的唯一选择。

## 2. 表、关系与约束

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| SQL，Structured Query Language | 结构化查询语言，用来定义、查询和修改关系数据 | SELECT查询案例，INSERT创建案例 |
| CRUD，Create/Read/Update/Delete | 创建、读取、更新、删除四类操作的合称 | 不是某个框架，也不限定每项必须用哪条路由 |
| DBMS，Database Management System | 数据库管理系统，管理数据的软件 | PostgreSQL是DBMS；不是某一张表 |
| schema，模式 | PostgreSQL中组织表等对象的命名空间 | 与“JSON Schema描述数据形状”不是同一种用途 |
| table/row/column，表/行/列 | 一类记录、其中一条记录及其属性 | cases表、一条案例、title列 |
| entity，实体 | 业务中需要独立识别的事物 | 案例、作者、标签 |
| PK，Primary Key，主键 | 唯一识别一行的列或列组合，不能为空 | cases.id；case_tags用两列组成联合主键 |
| FK，Foreign Key，外键 | 要求非空引用值匹配被引用表中的键 | cases.author_id引用authors.id |
| constraint，约束 | 数据库在写入时维护的规则 | NOT NULL、UNIQUE、CHECK及外键 |
| NULL，空值标记 | 表示缺失、未知或不适用，具体由业务约定 | 未指定作者；不是0、空字符串或false |
| JOIN，连接查询 | 根据关联条件组合多张表的行 | 通过作者编号查询案例及作者名 |
| normalization，规范化 | 按依赖关系组织数据，减少更新异常 | 作者名单独维护，案例保存其编号 |

外键维护引用关系，不会自动复制作者姓名，也不代替操作权限。NULL条件用IS NULL判断；只有在需要时才通过LEFT JOIN保留没有作者的案例。[约束说明](https://www.postgresql.org/docs/16/ddl-constraints.html)

## 3. 应用怎样访问数据库

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| driver，数据库驱动 | 应用与数据库通信的程序库 | pg、psycopg；不是数据库本身 |
| parameterized query，参数化查询 | SQL结构与输入值分开传递 | WHERE id=$1，再单独传入[id] |
| Repository，仓储/数据访问层 | 集中组织查询与结果转换的一层代码 | CaseRepository负责案例读写 |
| ORM，Object-Relational Mapping | 对象关系映射，用对象模型组织关系数据访问 | 不是数据库；使用后仍需理解SQL与约束 |
| connection pool，连接池 | 保存并复用一组数据库连接 | pg.Pool；事务中要使用同一连接 |
| persistence，持久化 | 数据生命周期不只限于当前进程内存 | 重启同一文件型练习库后仍可读取 |
| PGlite | 本课使用的嵌入式PostgreSQL实现 | 练习可在本机进程中使用，不等于已验证远程连接池 |
| WASM，WebAssembly | 可由相应运行时执行的二进制指令格式 | PGlite借助它运行；不是另一种SQL语法 |

数据库表有id，并不表示浏览器应自行生成所有业务编号；本课由服务器创建编号并返回。参数化中的$1表示第一个值参数，不是把用户值写进SQL文本的字符串插值。

## 4. 事务、迁移与查询性能

| 术语与英文 | 含义 | 本课例子 |
|---|---|---|
| transaction，事务 | 将相关数据库操作组织为一个提交单元 | 创建案例并关联标签 |
| commit / rollback，提交/回滚 | 确认事务结果，或撤销未提交的本次改变 | COMMIT或ROLLBACK；不是任意历史数据的撤销按钮 |
| ACID | Atomicity原子性、Consistency一致性、Isolation隔离性、Durability持久性 | 分别理解整体提交、规则、并发观察与已提交结果的保留 |
| snapshot，快照 | 事务按隔离规则观察到的数据版本视图 | 不应直接当作完整数据库备份 |
| MVCC，Multi-Version Concurrency Control | 多版本并发控制，用数据版本组织并发访问 | PostgreSQL的读取与隔离机制，入门不要求实现 |
| migration，迁移 | 按版本记录和执行数据库结构变更 | 001_schema.sql建表，后续变更另增版本 |
| seed，种子数据 | 用于初始化或演示的固定数据 | 作者、案例和标签样本；不等于重置全部数据 |
| index，索引 | 辅助查找的数据结构，需要额外维护 | 按行业和创建时间组织查找；不保证所有查询都更快 |
| query plan，执行计划 | 数据库选择的查询执行步骤 | EXPLAIN用于观察扫描、连接等方式 |
| SQLSTATE | 五字符的SQL状态/错误代码 | 23503表示外键违反，不是HTTP状态码 |

ACID应结合[事务教程](#/part/6/f)逐项理解，不要将一致性理解成“没有定义的业务规则也会自动正确”。数据库事务也不自动撤回已经发出的邮件或外部API调用。[PostgreSQL事务](https://www.postgresql.org/docs/16/tutorial-transactions.html)

## 5. 读懂一行定义

```sql
id UUID PRIMARY KEY
```

id是列名，UUID是数据类型，PRIMARY KEY是约束。把它读成“用UUID类型保存编号，并用主键约束唯一识别每一行”，就能区分名称、类型与规则。

<details><summary>把id列设成UUID类型，但没有主键或唯一约束，是否已由数据库阻止重复？</summary><p>没有。类型限定值的表示，唯一性规则需要PRIMARY KEY或UNIQUE等约束。</p></details>

<details><summary>数据库返回23503，前端应当把它当作HTTP23503吗？</summary><p>不应。它是数据库SQLSTATE，后端应按业务契约映射为HTTP状态和可读错误。</p></details>

回到[第6讲主节](#/part/6)。术语核查：2026-11-05；其他机制的指定阅读沿用[数据库资料导读](labs/database-basics/READING_GUIDE.md)。
