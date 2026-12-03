# 登录与会话

## 启动案例库

使用 Node.js 20.18 或更新版本，从课程根目录运行：

```bash
cd labs/course-lab
npm ci --ignore-scripts
node scripts/init-env.mjs
npm run dev
```

打开 [案例库](http://127.0.0.1:3001)。初始化脚本会在本机生成 `.env`，已经存在时会保留原文件。练习账号 alice、bob 和 admin 共用其中的 `LAB_PASSWORD`。默认用内存保存会话与案例，重启后会回到初始数据。教学习题中使用练习口令，项目按自己的账号规则设置。

## 1. 服务端怎样核对口令？

账户记录保存的是**口令散列**。注册或准备账号时，口令和随机值一起交给专用算法，计算出用于核对的结果。登录时，使用相同的算法和记录里的参数核对输入。算法使用的随机值称为**盐**，同一个口令使用不同的盐也会得到不同的散列值。成本参数控制核对一次所需的计算量。

本课用 `bcryptjs` 准备账户和校验练习口令，成本参数为 10。开发真实应用时，根据框架和环境选用专用密码散列算法，检查口令长度限制并结合登录限流。需要选型时可读 [OWASP 密码存储指南](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)。

## 2. 登录成功后，谁存什么？

打开 `server/app.mjs`。在路由进入下面这段前，请求已完成来源、CSRF 令牌和字段检查。

```javascript
const user = await store.findUser(username);
if (!user || !await bcrypt.compare(password, user.passwordHash)) {
  fail(401, 'LOGIN_FAILED', '用户名或口令不正确');
}
await new Promise((resolve, reject) => req.session.regenerate(err => err ? reject(err) : resolve()));
req.session.userId = user.id;
req.session.csrf = token();
await new Promise((resolve, reject) => req.session.save(err => err ? reject(err) : resolve()));
res.json({user: visibleUser(user), csrf: req.session.csrf});
```

先用 `bcrypt.compare` 核对口令，再用 `regenerate` 换一个会话编号。新会话保存 `userId`，将来刷新时可用它重新查出用户。页面收到的 `user` 只有 `id`、`username` 和 `role`。登录失败统一显示「用户名或口令不正确」，减少从错误消息判断某个账号是否存在的机会。[OWASP 认证指南](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

为什么要换编号？匿名会话在登录前就已经存在。换号后，只有新会话记录代表已登录身份，旧的匿名编号不会随着这次登录获得权限。服务端也为新会话生成了新的 CSRF 令牌。前端从这次响应中更新令牌，供下次保存使用。想确认这些东西各在哪里，可以顺着以下关系找：

```text
浏览器的 case.sid Cookie → 会话编号 → 服务端会话（userId、csrf）
                                     userId → 用户记录 → user
前端 JavaScript 内存       ← 登录响应的 csrf
```

## 3. 浏览器为什么会带上 Cookie？

`express-session` 向浏览器发送包含会话编号的 Cookie，附带用于验证完整性的签名。相应的会话数据写在服务器一侧。后续请求能否发送该 Cookie，由浏览器按属性判断。[Express 会话中间件](https://expressjs.com/en/resources/middleware/session/)

| 属性 | 本机实验 | 对浏览器的影响 |
|---|---|---|
| `HttpOnly` | 开启 | 页面脚本无法用 `document.cookie` 读取它，符合条件的请求仍会带上 |
| `SameSite` | `Lax` | 限制部分跨站请求携带 Cookie |
| `Secure` | 本机 HTTP 默认关闭 | 真实 HTTPS 入口应结合代理配置验证 |
| `Max-Age` 或 `Expires` | 会话配置的有效期为一小时 | 浏览器按有效期管理 Cookie |

在源码里还能看到 `resave: false` 和 `saveUninitialized: false`。前者避免每次都覆盖未修改的会话，后者让没有内容变更的新会话无需保存。本课的首次会话查询会写入 CSRF 值，因此可建立匿名会话。换主机或部署后刷新失败时，可按[会话排查](#/part/8/i)逐步检查每个环节。

## 4. 退出时，服务端做了什么？

```javascript
await new Promise((resolve, reject) => req.session.destroy(err => err ? reject(err) : resolve()));
res.clearCookie('case.sid', {path:'/', httpOnly:true, sameSite:'lax', secure:secureCookie})
  .status(204).end();
```

先执行 `destroy`，让原会话编号在服务端失效。调用 `clearCookie` 时沿用原作用域，让浏览器清除相应 Cookie。页面再清空当前身份，并查询一次新的匿名会话。课堂可在网络面板观察到 `POST /api/logout` 返回 204，随后 `GET /api/session` 返回 `user: null)。

还要分清两个有效期。浏览器可以按 Cookie 的有效期停止发送它，服务端则按会话记录自己的规则判断能否继续使用。默认内存中保存的会话会随进程重启消失。实验也提供 PostgreSQL 路线，多实例部署还需核对共享会话库、签名配置和过期策略。[案例库说明](labs/course-lab/README.md) · [OWASP 会话管理指南](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 选读：会话编号与 JWT

**JWT**（JSON Web Token）是一种令牌格式，可携带签发者、用户标识或有效期等声明。它也能放在 Cookie 中。常见的签名 JWT 的载荷可以解码读取，因此不要把口令或密钥写入其中。服务端应按场景核验签名、算法、有效期、签发者和受众，再判断访问权限。[JWT 安全实践](https://www.rfc-editor.org/rfc/rfc8725.html)

服务端会话方案以服务器保存的记录为准，注销时可以直接删除当前会话。使用访问 JWT 时，需要明确令牌期限及撤销方案，并考虑令牌中的角色能否反映当前权限。计划接入学校统一身份时，可继续了解 OAuth 2.0 委托授权和 OpenID Connect 身份层。[OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html) · [OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html)

## 自检与参考答案

<details><summary>第一次访问会话接口，有了 Cookie 就算登录了吗？</summary><p>此时通常只建立了匿名会话，user 为 null。口令校验成功、服务端在新会话中保存用户编号后，后续请求才能恢复身份。</p></details>

<details><summary>如果页面只把用户名清空，会发生什么？</summary><p>页面变成未登录的样子，服务端原来的会话仍可能有效。退出接口要销毁会话，并让浏览器清除对应 Cookie。</p></details>
