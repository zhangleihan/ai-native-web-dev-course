# 资源授权

alice 想保存自己写的案例。服务端首先要从会话认出她，再确认她是这条案例的作者。两步都通过，才能修改数据。下面沿这条请求看代码。

## 1. 规则先写清楚

| 谁 | 做什么 | 预期结果 |
|---|---|---|
| 匿名用户 | 阅读公开案例 | 允许 |
| 普通用户 | 修改自己写的案例 | 允许 |
| 普通用户 | 修改别人写的案例 | 拒绝，数据保持原样 |
| 管理员 | 修改指定案例 | 允许 |
| 管理员 | 批准已经拒绝的提案 | 业务状态不允许 |

同一位用户对不同记录有不同权限。可以按**身份、资源、操作和业务状态**写出每一条规则。用户角色说明有哪些职责，记录归属说明是否拥有具体对象。审批还要看提案是否处于待审批状态。应用设计通常只给予完成职责所需的权限，并对未列出的操作默认拒绝。[OWASP 授权指南](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## 2. 从会话取用户，从存储取作者

在 `server/app.mjs` 中，登录检查根据会话里的 `userId` 查询用户，再把结果交给后面的路由。

```javascript
const login = async (req, res, next) => {
  req.user = req.session.userId ? await store.user(req.session.userId) : null;
  if (!req.user) fail(401, 'UNAUTHENTICATED', '请先登录');
  next();
};
```

这样，服务始终从自己保存的记录读取用户和角色。管理员在系统中被降为普通用户后，接下来的请求会使用更新后的角色。创建案例时，作者编号也由这个用户对象决定：

```javascript
const c = await store.createCase({...validCase(req.body), ownerId: req.user.id});
```

`validCase` 只返回标题、行业、难度。综合实验从可写字段组成新的对象，并忽略其余字段。第 5 讲的独立入门实验会拒绝额外字段。两处接口各有自己的校验约定。

## 3. 先查权限，再改数据

下面是内存存储中的核心逻辑，`actor` 是当前登录用户，`patch` 是通过字段校验的内容。

```javascript
const c = this.cases.find(c => c.id === id);
if (!c) fail(404, 'NOT_FOUND', '案例不存在');
if (c.ownerId !== actor.id && actor.role !== 'admin') {
  fail(403, 'FORBIDDEN', '不可修改其他用户的案例');
}
Object.assign(c, patch);
```

先找到案例，再核对作者或管理员身份，最后才写入。课程的 `PATCH` 接口要求标题、行业、难度三项齐全。如果从报告看到 `400 VALIDATION_ERROR`，先查字段或编号格式，因为这一步在归属检查之前。

数据库方案把同一条规则写入更新语句。第 4 个参数是案例编号，第 5 个是已认证用户编号，第 6 个是服务端根据用户角色算出的管理员标志。

```sql
UPDATE cases
SET title = $1, industry = $2, difficulty = $3
WHERE id = $4 AND (owner_id = $5 OR $6)
RETURNING *;
```

只有满足权限条件的行才进入更新。未更新任何行时，本实验再检查案例是否存在，分别返回 `404 NOT_FOUND` 或 `403 FORBIDDEN`。这样做也减少了先查询归属、稍后才写入带来的并发风险。数据库的外键和输入参数化各有作用，授权仍需在写操作中落实。

## 4. 怎样看出权限规则生效了？

在[九幕测试报告](#/part/8/g)中，作者编辑自己的案例返回 200，普通用户修改他人案例返回 `403 FORBIDDEN`。再看后一条的前后数据，确认标题和归属都保持原样。若只看到 403，还有可能在更早的来源或令牌校验处就失败了，需要查看具体错误码。

判断权限时，可以从三方面检查：

- **对象**。这位用户能操作当前记录吗？普通用户对自己的案例和别人的案例权限不同。
- **功能**。这位用户能用这项功能吗？审批仅开放给管理员。
- **字段**。这项操作允许写哪些数据？创建表单可以填写标题、行业和难度，作者由服务端分配。

前端根据权限显示相应按钮。用户权限或资源状态发生变化时，服务端响应仍是保存结果的依据。实际项目若有班级或团队，还要明确用户所属组织与资源之间的关系，并将同样的规则用于列表、详情、导出和事件订阅。

## 自检与参考答案

<details><summary>知道一条案例的 UUID，就能改这条案例吗？</summary><p>UUID 用于找到案例。是否允许修改，还要核对服务端记录的作者和当前用户的角色。</p></details>

<details><summary>如何区分权限生效和整个保存功能出了故障？</summary><p>先确认作者保存成功，再看其他用户被拒绝时的错误码和源记录是否保持原样。这三项能说明服务按预期区分了两种情况。</p></details>

## 阅读定位

[OWASP 授权指南](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)可用于查阅最小权限、默认拒绝与资源授权。[Full Stack Open 用户管理](https://fullstackopen.com/en/part4/user_administration/)和[令牌认证](https://fullstackopen.com/en/part4/token_authentication/)可用于比较另一种应用结构。
