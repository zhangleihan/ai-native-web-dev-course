# 容器部署

启动案例库，保存一条记录，再重建 Web 容器。用容器编号和案例编号判断你有没有同时做到「应用已替换」和「原数据还在」。建议用时 35–45 分钟。

## 1. 启动案例库

准备好能运行的 Docker、Compose 和 Node.js 20.18 或更新的兼容版本。首次构建需要联网拉取镜像和安装依赖。从课程根目录运行：

```bash
cd labs/course-lab
docker compose version
node scripts/init-env.mjs
docker compose up -d --build
docker compose ps -a
curl -fsS http://127.0.0.1:3001/api/health
```

预期健康接口返回 `status: ok`、`storage: postgres`、`model: mock`。如果请求失败，先用 `docker compose logs --tail=40 web db` 查看数据库是否就绪，Web 是否已开始监听。若自己的练习服务已经占用了 3001，可在它的终端停止后再启动这套服务。

## 2. 保存案例并记下编号

打开[案例库页面](http://127.0.0.1:3001)，用 alice 登录。练习口令是本机 `.env` 里的 `LAB_PASSWORD`。

1. 打开浏览器开发者工具的 Network（网络）面板。
2. 在「新建一条自己的案例」里创建一条容易认出的记录，例如「部署检查 A」。
3. 找到这次 `POST /api/cases`。预期返回 `201`，记下响应里的 `id` 和标题。

## 3. 重建 Web 后再查一次

继续在同一个终端操作，把第一行的占位值改成上一步的案例编号。

```bash
case_id='替换为创建响应中的 id'
curl -fsS "http://127.0.0.1:3001/api/cases/${case_id}"
docker compose ps -q web
docker compose up -d --no-deps --force-recreate web
docker compose ps -q web
```

记录前后两个 Web 容器编号。此次只替换 Web 容器，使用上一步构建好的镜像。等健康接口重新响应后，再运行：

```bash
curl -fsS "http://127.0.0.1:3001/api/cases/${case_id}"
```

如果两次容器编号不同，案例编号和标题却一致，就完成了验证。最后用 `docker compose stop` 停止本次练习，需要继续时可用 `docker compose start` 启动。

## 4. 留下验证记录

| 记录什么？ | 用来说明什么？ |
|---|---|
| 健康接口的存储模式 | 本次使用了 PostgreSQL |
| 创建结果和案例编号 | 哪条记录在重建前写入 |
| 重建前后的容器编号、查询结果 | Web 已替换，同一条记录仍可读 |

提交记录时省去口令和会话凭据。对照 [Compose 配置](labs/course-lab/compose.yaml)，指出哪一项把数据库文件保存在卷里。

手边暂时没有 Docker，可以先运行[持续集成](#/part/11/e)中的本机检查，并把容器启动与数据保留标为未实测。想比较新旧应用与数据库结构，可继续做[迁移演练](#/part/11/f)。
