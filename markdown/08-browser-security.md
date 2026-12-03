# 浏览器安全

案例库里有一条标题、一次保存请求，还有浏览器为请求带上的 Cookie。三个环节会遇到不同的安全问题。接下来依次看「文字怎么显示」「保存怎样确认」「跨源响应能否读取」。

## 1. 标题应当作为文字显示

假设案例标题是 `<strong>课堂标记</strong>`。API 可以照常保存这个字符串。显示时，页面应把尖括号也显示出来。把用户数据交给浏览器当作可执行内容，会带来**跨站脚本（XSS）**风险。网页、数据库和别的接口都可能传来用户填写的值，渲染时要采用适合当前上下文的处理方式。

原生 DOM 中可用 `textContent` 写入文字。React 的普通文本插值也会做相应转义。

```javascript
node.textContent = title;
```

```jsx
<h3>{item.title}</h3>
```

输入校验负责确认标题的类型与长度。输出转义负责让尖括号等字符以文字出现。若产品需要展示富文本，应定义允许的标签和属性，并用可靠的 HTML 清洗方案。内容安全策略（CSP）还可以规定页面允许加载或执行的资源，作为额外保护。[OWASP XSS 防护指南](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

可以在自己的实验案例里填入上面的普通标记文字，看看页面是否显示出尖括号，再点开[九幕测试报告](#/part/8/g)的第八幕。报告用 React 的服务端渲染检查这条文本的转义结果。

## 2. 保存操作怎样确认来自当前会话？

浏览器会为符合条件的请求自动带上 Cookie。**跨站请求伪造（CSRF）**指借助这种自动携带机制，让用户在无意中发出会改变数据的请求。只要操作改变了服务端状态，攻击就可能造成影响，响应能否被读到是另一个问题。

案例库的做法是给每个会话生成一个随机令牌。页面从会话接口或登录响应取得它，保存时在 `X-CSRF-Token` 请求头发送。服务端比较请求头和当前会话中的值。对带有 `Origin` 的写请求，本课也会检查它是否与配置的公开入口一致。[OWASP CSRF 防护指南](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

```javascript
if (req.headers.origin && req.headers.origin !== publicOrigin) {
  fail(403, 'ORIGIN', '请求来源不允许');
}
if (!equal(req.headers['x-csrf-token'], req.session.csrf)) {
  fail(403, 'CSRF', '请刷新登录状态后重试');
}
```

先核对来源，再核对令牌。出现 `403 ORIGIN` 时，先看浏览器打开的地址是否与配置一致。出现 `403 CSRF` 时，核对页面是否使用了当前会话的令牌。登录建立新会话后，页面从登录响应更新令牌。

Cookie 的 `SameSite=Lax` 可以减少它在部分跨站请求中的发送，`HttpOnly` 可以限制脚本直接读取。应用还需要按写请求检查令牌，并把用户填写的内容正确显示出来。[Cookie 属性](#/part/8/d)

## 3. 跨源响应能否读取？

第 7 讲已经见过同源规则。浏览器以协议、主机和端口识别一个**源**。同一台电脑上的 `127.0.0.1:3001` 和 `127.0.0.1:3002` 分属两个源。Cookie 的适用范围采用另一套规则，端口变化本身不会将它隔开。[MDN 同源策略](https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Same-origin_policy)

**跨源资源共享（CORS）**让 API 声明哪些页面可以读取它的跨源响应。浏览器会据此放行或限制脚本访问，对某些请求先进行预检。保护保存接口时，服务端仍应独立确认用户身份、资源权限和写请求校验。本课案例库页面和 API 从同一个入口提供。报告里的 Node.js 测试用于核对服务端结果，浏览器的跨源策略需要在真实页面另行观察。[MDN CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) · [第 7 讲跨源联调](#/part/7/f)

| 想确认什么 | 从哪里查 |
|---|---|
| 标题是否按文字显示 | 看页面或检查 React 渲染结果，理解 XSS 防护 |
| 写请求为何被拒绝 | 查看接口的 `error.code`，核对来源或 CSRF 令牌 |
| 页面脚本为何读不到跨源响应 | 查看浏览器控制台与响应头，检查 CORS 设置 |

数据库连接串、会话签名密钥和模型密钥应保存在服务端。分享调试记录时，可保留方法、路径、状态码和错误码，去掉口令、Cookie、令牌等实际值。

## 自检与参考答案

<details><summary>标题通过了长度检查，渲染时还要考虑什么？</summary><p>要让它作为文字显示。长度检查只负责输入约束，页面用文本插值处理输出。</p></details>

<details><summary>浏览器读不到跨源响应，能据此判断服务端没有写入数据吗？</summary><p>还需查看服务端。CORS 涉及浏览器能否访问响应，写操作有没有执行取决于请求和接口自己的检查。</p></details>
