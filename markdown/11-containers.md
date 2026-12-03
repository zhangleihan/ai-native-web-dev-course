# 镜像、端口与数据卷

从案例库的两个文件读起。Dockerfile 告诉 Docker 怎样做出 Web 镜像，Compose 文件告诉它怎样启动 Web 和数据库。顺着「构建镜像 → 启动服务 → 读写数据」找对应配置。 [Dockerfile](labs/course-lab/Dockerfile)、[Compose 文件](labs/course-lab/compose.yaml)

## 1. 为什么 Dockerfile 里有两个 FROM？

每个 `FROM` 开始一个构建阶段。本例用第一个阶段安装编译依赖并构建 React，得到 `dist/`。第二个阶段用 `npm ci --omit=dev` 安装运行依赖，用 `COPY --from=build` 取出刚才构建好的页面，再加入服务端代码和迁移文件。`USER node` 为运行进程指定普通用户，`CMD` 给出默认启动命令，Compose 中的 `command` 可以替换它。

两个阶段分别留下所需文件，所以 esbuild 等工具可以留在构建阶段。先复制包清单和锁文件，再复制源码。如果只有源码变化，构建器通常能复用依赖安装层。 [Docker 多阶段构建](https://docs.docker.com/build/building/multi-stage/)

## 2. 宿主机和容器各用哪个端口？

```text
浏览器 → 电脑的 127.0.0.1:3001 → Web 容器的 3001
                                 ↓
                      Compose 网络中的 db:5432
```

`HOST=0.0.0.0` 让 Express 在容器的各个网络接口上收请求。`127.0.0.1:3001:3001` 将电脑的本地 3001 转到 Web 容器的 3001。Dockerfile 的 `EXPOSE 3001` 声明应用使用的端口，Compose 的 `ports` 执行映射。数据库只需要接收 Web 容器的请求，因此本例在内部使用 `db:5432`。 [Compose 网络](https://docs.docker.com/compose/how-tos/networking/)

若要改电脑上的访问端口，同时改映射中的宿主机端口和 `PUBLIC_ORIGIN`。容器内仍可监听 3001。页面能打开但写入收到 `ORIGIN`，先比对地址栏与 `PUBLIC_ORIGIN` 的协议、主机和端口。 [第8讲会话排查](#/part/8/i)

## 3. 启动时先等什么？

Compose 先启动数据库，用 `pg_isready` 检查 PostgreSQL 是否可以接受连接。数据库就绪后，Web 依次执行迁移、准备练习数据、开始监听。它们通过 `&&` 串联，前一步失败会让后一步停下。数据库就绪表示它能接受连接，应用还要用自己的账号访问表，才能处理业务请求。 [Compose 启动顺序](https://docs.docker.com/compose/how-tos/startup-order/)

## 4. 配置与数据分别放在哪？

- **运行配置。** Compose 从本机 `.env` 取得选定变量，并在启动时传给服务。`.dockerignore` 将该文件排除在构建内容之外。把变量的用途写进示例配置，口令留在运行环境。已有数据卷中的账号由初始化时创建，后来只改环境变量不会自动更改原口令。 [配置示例](labs/course-lab/.env.example)
- **数据库数据。** `case-data` 挂载到 PostgreSQL 的数据目录。停止、启动或重建 Web 都保留该卷。这里的 `docker compose down` 会移除容器和项目网络，按默认选项保留命名卷。删掉卷后，恢复依赖可用备份。 [Docker 卷](https://docs.docker.com/engine/storage/volumes/)

## 5. 出了问题先看哪里？

| 现象 | 先查哪里？ |
|---|---|
| 镜像构建失败 | 找最先失败的步骤，是拉取镜像、安装依赖还是编译 |
| Web 一直没启动 | 用 `docker compose ps -a` 看状态，再从日志找数据库就绪、迁移和监听结果 |
| Web 在运行，浏览器连不上 | 对照监听地址、端口映射和电脑上的端口占用 |
| 能打开页面，查不到原记录 | 核对案例编号、实际存储模式、Compose 项目和数据卷 |
