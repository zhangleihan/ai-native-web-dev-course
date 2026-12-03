# 术语速查

这页适合在读报文或代码时查阅。先找眼前的问题，再找对应的词。第一次学习可先读[登录与权限](#/part/8/b)，随着实验回来看表。

## 登录时，什么东西存在哪里？

| 术语 | 在本课是什么意思 |
|---|---|
| 身份认证（Authentication） | 验证你是谁。例如，服务端核对 alice 的账号与口令 |
| 会话（Session） | 服务端为一段交互保存的状态。练习会话里有用户编号和 CSRF 值 |
| 会话编号（Session ID） | 服务端用来查找会话记录的标识。用户编号说明是哪一位用户，会话编号说明是哪一次会话 |
| Cookie | 浏览器可以保存的数据。满足发送规则时，浏览器会随请求把它发给服务端。练习中的 `case.sid` 保存会话编号及其签名 |
| 凭据（Credentials） | 证明身份或访问资格的信息，例如口令或有效会话 Cookie |
| 口令散列（Password Hashing） | 用专门算法生成可校验的值。登录时按算法核对口令，数据库保存的是核对所需的散列及参数 |
| 盐（Salt） | 计算散列时用的随机值。相同口令也能得到不同的存储结果，盐通常随结果保存 |
| 成本参数（Cost Factor） | 调节计算或内存开销的参数。取值需结合算法与运行环境 |
| 令牌（Token） | 为特定用途生成的值。会话中的 CSRF 令牌用来核对写请求。持有者令牌（Bearer Token）可用来证明访问资格，应防止泄露 |

**换号、过期和撤销**是三件事。登录成功后，应用换一个会话编号，避免旧匿名编号继承新权限，这叫**会话轮换**。会话超过有效期，服务端可判定它已**过期**。注销主动让原会话失效，属于**撤销**。会话标识在登录前后被固定不变，会带来**会话固定**风险。参见[登录与会话](#/part/8/d)和 [OWASP 会话管理](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)。

## 保存时，服务端怎样判断能否写入？

| 术语 | 在本课是什么意思 |
|---|---|
| 授权（Authorization） | 决定当前用户能否对某条记录做某项操作 |
| 归属（Ownership） | 记录属于谁。案例用 `ownerId` 保存归属 |
| 基于角色的访问控制（RBAC） | 按角色授予一组权限。例如管理员可以进入审批流程，再按提案状态处理 |
| 最小权限（Least Privilege） | 给用户或程序足够完成任务的权限 |
| 默认拒绝（Deny by Default） | 缺少允许规则时拒绝访问 |
| 信任边界（Trust Boundary） | 数据从不同信任范围进入时，要重新判断其来源和内容。服务端收到客户端填写的案例字段就是一例 |
| 对象级、功能级和字段级越权 | 分别指超出权限操作某条记录、使用某项功能，或读写某个字段 |
| 拒绝用例（Negative Test） | 让测试验证拒绝是否按预期发生，并核对数据有没有改变 |

编号帮助服务端找到案例，服务端再从会话和存储取得授权所需的信息。响应为 401 时，通常先查是否具有有效身份。响应为 403 时，继续读错误码，区分写请求校验与资源授权。[资源授权](#/part/8/e)

## 浏览器里的几个英文缩写

| 术语 | 要处理的问题 |
|---|---|
| XSS（Cross-Site Scripting，跨站脚本） | 用户数据被解释成可执行内容。普通标题用文本插值等方式显示 |
| CSRF（Cross-Site Request Forgery，跨站请求伪造） | 借助浏览器自动携带凭据，促成未经用户同意的操作。案例库对写请求校验会话对应的令牌 |
| CORS（Cross-Origin Resource Sharing，跨源资源共享） | 服务端声明哪些跨源网页脚本可以读取响应 |
| CSP（Content Security Policy，内容安全策略） | 服务端可以声明页面允许加载或执行哪些资源 |
| HTTPS / TLS（Transport Layer Security） | HTTPS 使用 TLS 保护 HTTP 传输 |

**输入校验**检查类型、长度等规则。**输出转义**让有特殊意义的字符按文字显示。**HTML 清洗**用于需要保留部分富文本的场景，处理允许的标签、属性和链接等内容。[浏览器安全](#/part/8/f)

Cookie 上的属性也各有分工。**HttpOnly** 限制脚本直接读取。**Secure** 要求符合安全传输条件。**SameSite** 决定部分跨站请求能否携带它。**Origin（源）**由协议、主机和端口确定。Cookie 的匹配还要看主机范围及属性。同一主机换端口可能跨源，Cookie 的匹配规则却没有以端口隔开的条件。[MDN Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)

## 选读：JWT 和统一登录

**JWT** 全称 JSON Web Token，是一种存放**声明（Claim）**的令牌格式。声明可以说明签发者（`iss`）、接收方（`aud`）、主体（`sub`）和过期时间（`exp`）。常见的签名 JWT 采用 `header.payload.signature` 形式。它的头部和载荷经 Base64URL 编码，通常可以读出。服务端要验证签名并检查适用声明，才能决定如何使用令牌。[RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html) · [JWT 安全实践](https://www.rfc-editor.org/rfc/rfc8725.html)

编码、加密和签名用途不同。**编码**改变数据的表现形式。**加密**用密钥保护内容，对应的授权方可以解密。**数字签名**或**消息认证码（MAC）**可用来核对完整性和来源，分别使用公私钥机制或共享密钥。使用口令散列时，服务端关注的是能否核对用户提交的口令。

| 术语 | 基本用途 |
|---|---|
| OAuth 2.0 | 委托授权，让应用在约定范围内访问资源 |
| OIDC（OpenID Connect） | 在 OAuth 2.0 基础上提供身份层，使用 ID Token 等机制传递认证信息 |
| SSO（Single Sign-On，单点登录） | 一次登录后，可以使用接入同一登录体系的多个应用 |
| MFA（Multi-Factor Authentication，多因素认证） | 使用不同类别的认证因素，例如知道的口令和持有的认证器 |

案例库使用服务端会话。接入统一身份服务时，可从 [OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749.html)、[OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html)和 [OWASP 认证指南](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)查阅细节。
