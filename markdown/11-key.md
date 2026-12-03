# Docker 与部署：让项目在另一台电脑上运行

## 学习目标与课前准备

你在自己的电脑上把案例库跑通了。把代码交给同学后，他还要准备 Node.js、数据库和启动配置。更换 Web 服务时，你还得确认刚保存的案例依然读得到。本讲用 Docker 把这两件事做一遍：在本机按同一份配置启动服务，再替换 Web 容器并查询原记录。

先复习第6讲的数据库和第10讲的测试命令。课堂部署需要 Docker、Compose 和 Node.js。先读下面的过程，再打开[容器部署](#/part/11/b)，按步骤对照自己电脑上的结果。

## 1. 代码如何变成运行中的服务？

```text
项目源码与锁文件
    ↓ 按 Dockerfile 构建
Web 镜像（运行环境、依赖和应用文件）
    ↓ Compose 提供配置并启动
Web 容器（正在处理请求）
```

**镜像**像一份准备好的应用包。本课的 Web 镜像里有 Node.js、应用依赖和构建好的页面。用这个镜像启动一个实例，就得到运行 Express 的**容器**。新实例启动时，Compose 会传入数据库地址等设置。开发者可以共用一份镜像，给各自的环境提供不同配置。[Docker 镜像](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/)

应用还需要 PostgreSQL。课堂使用同一份 Compose 文件启动 `web` 和 `db` 两个服务。它写明每个服务怎样启动、彼此怎样连接，以及数据放在哪里。

## 2. 一次请求经过哪里？

```text
浏览器 → 127.0.0.1:3001 → Web 容器 → db:5432 → PostgreSQL
```

浏览器打开的是电脑上的 3001 端口，Docker 把请求转给 Web 容器。Web 查找数据库时用的是 Compose 网络里的服务名 `db`。如果在 Web 容器内填 `localhost:5432`，它会去找自己容器里的 5432，这就连不到数据库了。端口配置怎样对应，见[镜像、端口与数据卷](#/part/11/d)。

## 3. 重建 Web 后，案例还在吗？

设想刚刚保存了一条「部署检查 A」。Web 收到请求后把它写进 PostgreSQL，数据库把文件保存在名为 `case-data` 的**卷**中。卷由 Docker 单独管理，可以在容器替换后继续使用。

课堂用同一条案例做对照。先确认服务报告 `storage: postgres`，然后创建案例并记下编号。重建 Web 容器后，比较新旧容器编号，再按原案例编号查询。容器编号变化且同一条记录仍能查到，说明 Web 被替换后，数据仍可通过应用读取。

打开首页只说明页面有响应。健康接口能报告使用了哪种存储。实际创建、查询和重建后的再次查询，才依次检查到写入、读取和数据保留。[Docker 卷](https://docs.docker.com/engine/storage/volumes/)

## 4. 把检查写进交付流程

[持续集成](#/part/11/e)可以在每次提交后自动安装依赖、运行第10讲的测试和构建。本机部署则要另外验证实际地址、数据库和数据卷。以后如果发布还涉及数据库改表，先按[数据库迁移与版本回退](#/part/11/f)检查旧版应用能否访问新结构。

## 自检与参考答案

<details><summary>为什么浏览器访问 127.0.0.1:3001，Web 却用 db:5432？</summary><p>两段请求的起点不同。浏览器通过电脑发布的端口进入 Web。Web 与数据库在 Compose 网络中，用服务名 db 找到数据库。</p></details>

<details><summary>容器编号变了，原来的案例仍能读到，说明了什么？</summary><p>Web 容器完成了替换，数据库仍能读取先前保存的记录。本例中记录保存在数据库的数据卷里。</p></details>

## 阅读定位

先完成容器练习。想查某一步的配置，再读 Dockerfile 和 Compose 文件。 [Docker 多阶段构建](https://docs.docker.com/build/building/multi-stage/)、[Compose 启动顺序](https://docs.docker.com/compose/how-tos/startup-order/)
