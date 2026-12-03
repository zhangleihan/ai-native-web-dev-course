# 会话排查

点「登录」成功，刷新后却回到登录表单。这时沿着会话编号走一遍：服务端有没有发给浏览器、浏览器有没有收下、下次请求有没有带上、服务端能不能找到会话。每一步都有对应的证据。

## 1. 刷新后掉线，从两条请求里找原因

按[登录与会话](#/part/8/d)启动案例库。打开网络面板并保留日志。登录后刷新，再对照 `POST /api/login` 和 `GET /api/session`。

| 顺序 | 要确认的事 | 在哪里看 |
|---|---|---|
| 1 | 服务端发出名为 `case.sid` 的 Cookie | 登录响应的 `Set-Cookie` |
| 2 | 浏览器已经保存 | 浏览器的 Cookie 存储面板 |
| 3 | 刷新后的请求带了这个 Cookie | 会话查询的请求头 |
| 4 | 服务端认出当前用户 | 会话查询响应中的 `user` |

如果第一步找不到 `Set-Cookie`，先核对服务如何识别 HTTP 或 HTTPS。第二步或第三步失败，查看浏览器给出的拒收或未发送原因，再核对主机、路径和 Cookie 属性。若已送到服务端、响应却是 `user: null`，继续查会话是否过期、已退出或因重启而丢失。[MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

切换本机地址时也要注意。用 `localhost` 登录，再换成 `127.0.0.1`，浏览器会按不同主机管理 Cookie。相同主机改端口会改变网页的源，但 Cookie 的匹配规则不以端口划分。记录时只写 Cookie 名称、属性和是否发送，隐藏实际值。[MDN Origin](https://developer.mozilla.org/en-US/docs/Glossary/Origin) · [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

## 2. 一个标签页退出，另一个为何还显示用户名？

同一浏览器配置中的两个标签页可以共用 Cookie。案例库页面自己显示的用户名和当前 CSRF 值则在各页的内存中。当标签页 A 退出，服务端会销毁会话，浏览器清除原 Cookie。标签页 B 如果还停在退出前的画面，显示的用户名就会暂时保留。刷新 B 后，页面再查服务端，才会更新显示。

试着按下面的顺序观察：

1. 用同一地址打开两个标签页。在 A 登录 alice，再刷新 B。确认两页都显示 alice。
2. 在 A 点「退出登录」，查到 204 响应。先看 B 在未刷新时显示什么。
3. 刷新 B。找到这次 `GET /api/session`，比较响应中的 `user` 与页面显示。

如果项目需要多个标签页及时同步状态，可以在页面重新获得焦点时查询会话。用户有尚未保存的草稿时，可保留草稿并提示重新登录。

## 3. 部署后，区分浏览器入口和应用监听地址

部署时，浏览器可能通过 HTTPS 访问代理，再由代理通过内网 HTTP 转发给 Express。

```text
浏览器 → https://cases.example.test → 代理 → 内网 HTTP → Express
```

示意中的公开入口为 `https://cases.example.test`。本课的 `PUBLIC_ORIGIN` 应和浏览器使用的入口一致，只含协议、主机和端口。如果写请求响应 `403 ORIGIN`，把网络面板的 `Origin` 与这个配置逐字比较。[第 11 讲网络与端口](#/part/11/d)

启用 `COOKIE_SECURE=true` 后，会话中间件需要把请求识别为 HTTPS 才会发出相应 Cookie。当前例子未配置代理信任。实际部署时，根据拓扑限定受信任的代理，由代理设置正确的转发协议，然后从浏览器核实登录响应是否带 `Secure`、刷新时是否送出了 Cookie。[Express 代理说明](https://expressjs.com/en/guide/behind-proxies/) · [Express 会话中间件](https://expressjs.com/en/resources/middleware/session/)

会话存在进程内存中，重启后会丢失。采用数据库保存会话时，排查多个实例之间的登录状态还要核对会话库和签名配置是否一致。[案例库存储说明](labs/course-lab/README.md)

<details><summary>登录响应有 Set-Cookie，刷新请求却没有 Cookie，从何处查起？</summary><p>先确认浏览器是否接受了该 Cookie，再核对刷新地址是否符合它的主机、路径和安全属性。收到响应头只是传递过程的第一步。</p></details>
