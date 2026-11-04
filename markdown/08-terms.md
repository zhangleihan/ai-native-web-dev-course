# 第8讲术语：身份、会话与Web安全

本讲围绕一个过程理解术语：alice登录后，服务器识别其身份，但仍会拒绝她修改bob的案例。Cookie、会话和CSRF令牌分别承担不同职责，不能只凭“登录成功”判断请求是否安全。

## 1. 认证、授权与会话：三个不同问题

| 术语与英文 | 中文解释 | 本课例子 |
|---|---|---|
| 身份认证，Authentication | 验证请求者所声称的身份 | 校验alice的用户名与口令 |
| 授权，Authorization | 判断某个主体能否对资源执行指定操作 | alice无权修改bob的案例 |
| 会话管理，Session Management | 在多次请求间延续交互状态，并管理其有效期与失效 | 后续请求通过会话关联已登录用户 |
| 凭据，Credentials | 用于证明身份或访问资格的信息 | 口令、有效的登录会话Cookie；不应随日志公开 |
| 主体，Principal | 发起访问的用户或程序身份 | 服务器确认的alice，而不是表单自报的userId |
| 信任边界，Trust Boundary | 数据跨入不同信任范围、需要重新检查的位置 | 浏览器提交ownerId，服务器不能直接相信 |

```text
提交用户名与口令 → 认证：确认为alice
保存会话并返回Cookie → 后续请求能关联该身份
请求修改bob案例 → 授权：检查归属，不允许，返回403
```

匿名会话也可以存在，因此“有会话”不等于“已登录”；登录后也仍需逐次检查操作权限。参见[OWASP认证](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)与[授权指南](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)。

## 2. Cookie、会话标识与令牌：它们在哪一层

| 名称 | 含义 | 容易混淆的地方 |
|---|---|---|
| Cookie | 浏览器按规则保存并随匹配请求发送数据的机制 | 可以保存会话标识，也可保存偏好；有Cookie不代表已认证 |
| 服务端会话，Server-side Session | 服务器保存跨请求状态，客户端持有关联标识 | 本课userId与csrf在服务端，不必都写进Cookie |
| 会话标识，Session ID | 用来查找会话记录的标识值 | 不是用户id，应避免可预测并保护其机密性 |
| 令牌，Token | 具有特定用途的凭据或校验值的统称 | 必须说明是哪种令牌；并非所有Token都表示已登录 |
| CSRF令牌，CSRF Token | 与会话绑定、用来校验状态变更请求的随机值 | 本课匿名会话也有它；不能代替身份与权限检查 |
| 持有者令牌，Bearer Token | 持有并出示有效值即可使用其代表的访问资格 | 不是一种固定文件格式；泄露后可能被冒用 |

本课express-session的Cookie主要携带带完整性保护的会话标识，服务器据此加载会话记录。Cookie是传递机制，会话是状态管理方案，JWT是令牌格式，三者不是同一层的互斥选择。[express-session](https://expressjs.com/en/resources/middleware/session/)、[MDN Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)

跟踪源码时，依次找到`req.session.userId`、服务端加载的`req.user`、资源的`ownerId`。前者关联登录状态，后两者用于资源授权；请求体自带的role不能覆盖它们。

## 3. JWT：能读懂字段不等于验证成功

**JWT**全称**JSON Web Token**，是一种承载声明的紧凑令牌格式。**声明（Claim）**是关于身份、签发者、接收方或时间等信息的字段。常见的签名JWT采用三个以点分隔的部分：

```text
header.payload.signature
头部    声明载荷   签名或消息认证码
```

这里说的是常见签名形式，不代表所有JWT都只有三段；JWT也可以使用加密形式。常见签名JWT的头部和载荷经Base64URL编码通常可被读出，不能当作秘密存储空间。**解码只是读取，验签才是完整性与来源验证的一部分**，还要按预期规则验证声明。[RFC7519](https://www.rfc-editor.org/rfc/rfc7519.html)

| 常见声明 | 含义 | 验证时关注什么 |
|---|---|---|
| sub，Subject | 主题，常用于表示用户等主体 | 身份标识的含义与适用范围需由系统约定 |
| iss，Issuer | 签发者 | 是否来自预期签发者 |
| aud，Audience | 预期接收方 | 是否签发给当前服务 |
| exp，Expiration Time | 过期时间 | 当前是否已超过允许有效期 |

这些字段是否必须出现由协议或应用约定决定，不能只写“JWT有exp就安全”。应使用成熟库，限制可接受算法与密钥，验证预期声明，并设计失效与撤销方式。本课没有JWT登录实现，仍以服务端会话为实践主线。[JWT安全实践RFC8725](https://www.rfc-editor.org/rfc/rfc8725.html)

## 4. 散列、盐、加密、签名与编码

| 术语 | 含义 | 本讲如何区分 |
|---|---|---|
| 密码散列，Password Hashing | 把口令处理成可验证的表示，采用专门算法增加猜测成本 | 登录时验证，不把已存结果解密回口令；仍需抵御离线猜测 |
| 盐，Salt | 每份密码散列使用的随机值，通常随结果保存 | 让相同口令可产生不同表示；不是另一个需要用户记住的秘密 |
| 成本参数，Cost Factor | 调节算法计算或内存开销的参数 | 成本需结合算法与环境；不同算法的数字不能直接比较 |
| 加密，Encryption | 使用密钥把内容转换为密文，授权方可解密 | 保护内容机密性；不替代密码散列验证 |
| 数字签名 / 消息认证码（MAC） | 分别使用公私钥机制或共享秘密等方式验证完整性与来源 | 不等于把内容隐藏；具体保证取决于算法、密钥和验证方式 |
| Base64URL编码 | 将字节表示成便于URL等场景传输的字符形式 | 是表示转换，不提供保密性，不证明签发者可信 |

bcrypt和Argon2id都是专用密码散列算法，不是加密算法。本课用bcryptjs与教学成本参数验证口令；Argon2id是官方指南中的拓展阅读。会话Cookie所说的“签名”也不能理解为内容已经加密。[OWASP密码存储](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

## 5. 资源授权中的词语

| 术语与英文 | 含义 | 本课对应行为 |
|---|---|---|
| RBAC，Role-Based Access Control | 基于角色的访问控制 | 管理员才具备审批资格，但仍要检查业务状态 |
| 所有权，Ownership | 主体与资源之间的归属关系 | item.ownerId是否等于当前用户id |
| 最小权限，Least Privilege | 只授予完成职责所需的权限 | 普通用户不能调用管理功能 |
| 默认拒绝，Deny by Default | 没有明确允许规则时拒绝访问 | 新增接口不能因遗漏检查就向所有人开放 |
| 对象级越权 | 访问或修改无权操作的具体资源 | alice把请求中的编号换成bob案例编号 |
| 功能级越权 | 调用身份无权使用的功能 | 普通用户调用审批接口 |
| 字段级越权 | 写入或读取无权操作的字段 | 在创建请求中夹带role或ownerId |
| 负向测试，Negative Testing | 用不满足条件的请求检查拒绝行为 | 不仅观察403，还核对数据未改变 |

UUID说明资源“是哪一条”，授权决定当前主体“能否操作它”。前端隐藏按钮、数据库外键和参数化SQL都有各自用途，不能替代资源授权。继续阅读[权限表与负向验证](#/part/8/e)。

## 6. XSS、CSRF与CORS：防护目标不同

| 缩写与英文全称 | 中文含义与问题 | 本课防护或观察点 |
|---|---|---|
| XSS，Cross-Site Scripting | 跨站脚本：不可信输入被当成可执行内容 | 标题按文本渲染，避免将其直接交给innerHTML |
| CSRF，Cross-Site Request Forgery | 跨站请求伪造：借浏览器自动携带凭据，诱导非用户本意的操作 | 写请求校验会话绑定的CSRF值，并检查存在的Origin |
| CORS，Cross-Origin Resource Sharing | 跨源资源共享：服务器声明允许浏览器页面跨源读取响应的条件 | 不等于身份认证，也不能阻止所有跨站请求被发送 |
| CSP，Content Security Policy | 内容安全策略：限制页面加载或执行资源的来源与方式 | 是额外防线，不替代正确处理输出内容 |

**输入校验**检查数据是否符合业务规则；**输出转义**让特殊符号在对应上下文中按数据展示；**HTML清洗**在允许部分富文本时去除危险结构。标题长度合法，不代表它可以直接作为HTML插入。原理与例子见[浏览器安全](#/part/8/f)及[OWASP XSS指南](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)。

本课CSRF令牌通过JSON返回，前端在`X-CSRF-Token`头中显式发送。仅携带Cookie但缺少正确CSRF值的写请求会被拒绝；同源XSS若能读取该值并发请求，则仍可能造成破坏，因此两种防护都需要。[OWASP CSRF指南](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## 7. Cookie属性与传输安全

| 名称 | 含义 | 不能据此推断 |
|---|---|---|
| HttpOnly | 不向普通页面脚本的Cookie读取接口暴露该Cookie | 不能据此断言XSS无法借当前身份发请求 |
| Secure | 限制Cookie在适用的安全传输条件下发送，通常要求HTTPS | 不是给Cookie内容单独加密；本课HTTP回环实验默认false |
| SameSite | 控制Cookie在部分跨站请求中的携带行为 | Lax不等于阻止所有CSRF，同站也不等于同源 |
| Origin，源 | 对本课HTTP地址，由协议、主机和端口共同确定 | 换端口会跨源，但Cookie作用域不按端口隔离 |
| HTTPS / TLS | HTTPS是在TLS保护的连接上传输HTTP；TLS为Transport Layer Security，传输层安全协议 | 保护传输不能替代身份与资源授权，也不自动修复XSS |

这些属性需要结合应用与部署条件理解。本课用localhost或127.0.0.1学习时，应保持地址一致；不要用换端口代替账号隔离。详细跨源概念可回看[第7讲术语](#/part/7/g)。[MDN Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)

## 8. 轮换、固定、过期与撤销

| 术语 | 含义 | 本课例子 |
|---|---|---|
| 会话轮换，Session Regeneration | 建立新会话标识，按需重建状态 | 登录成功后regenerate，再写入userId与新的CSRF值 |
| 会话固定，Session Fixation | 让攻击者已知的会话标识在受害者登录后仍然有效 | 登录后轮换，避免把旧匿名标识直接升级为登录身份 |
| 过期，Expiration | 超过规定时间后不再有效 | Cookie期限与服务端会话期限需配合，不能只观察浏览器 |
| 撤销，Revocation | 主动使原本可能仍有效的凭据或会话失效 | 退出销毁当前服务端会话；本课未实现全设备撤销 |
| 重放，Replay | 再次使用先前的请求或凭据 | 保存旧Cookie，退出后再请求，核对已不能访问受保护接口 |

401通常表示缺少有效认证，403表示拒绝访问，但本课在登录检查前先检查来源与CSRF，所以匿名写请求也可能先得到403。应结合请求前提解释状态码，而不是机械背诵。操作步骤见[九幕演示](#/part/8/g)。[OWASP会话管理](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

## 9. 拓展词语：认识边界即可

| 名称与英文 | 基本含义 | 本讲边界 |
|---|---|---|
| OAuth 2.0 | 委托授权框架，让客户端在许可范围内访问资源 | 不是密码散列算法，也不能单凭“用了OAuth”就认为完成了用户登录 |
| OIDC，OpenID Connect | 在OAuth 2.0之上提供身份层，规定ID Token等机制 | ID Token用于表达认证相关信息，不应随意作为API访问令牌 |
| SSO，Single Sign-On | 单点登录，让多个应用共享一次登录体验 | 不是JWT的别名；跨应用信任需要协议与配置 |
| MFA，Multi-Factor Authentication | 多因素认证，组合不同类别因素，如知道的口令和持有的认证器 | 输入两次口令不是两个不同类别因素 |

这些是概念拓展，本课没有实现外部身份提供方、单点登录或MFA。参见[OAuth 2.0 RFC6749](https://www.rfc-editor.org/rfc/rfc6749.html)、[OpenID Connect Core](https://openid.net/specs/openid-connect-core-1_0.html)与[OWASP认证指南](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)。

## 10. 用三个问题检查理解

<details><summary>alice的Cookie与CSRF值都有效，修改bob案例仍返回403。是哪项检查未通过？</summary><p>资源授权未通过。身份认证和请求防伪造检查成功，不代表alice拥有bob案例的修改权限；还要核对失败后数据未改变。</p></details>

<details><summary>可以解码JWT的payload，是否说明它可信，或里面可以保存口令？</summary><p>都不是。编码不是加密，能够读取不表示签名及声明验证成功。不能把口令放入常见签名JWT的可读载荷。</p></details>

<details><summary>给会话Cookie设置HttpOnly、SameSite=Lax，是否可以删除CSRF检查？</summary><p>不能直接据此删除。HttpOnly限制脚本读取Cookie，SameSite只限制部分跨站携带行为；本课仍结合来源与会话绑定令牌校验写请求，并分别处理XSS。</p></details>
