# 校验案例列表

用约 35 分钟完成一次小改动。你会先看到测试指出问题，再改代码、重跑测试。样本和测试已经备好，可以独立完成，也可以请 AI 协助写代码。

## 1. 看懂一次失败

使用 Node.js 20.18 或以上版本，从课程根目录执行以下命令。第5讲已装好 API 设计工具依赖的同学可以跳过安装。以下命令以 Bash 或 Zsh 为例。

```bash
cd labs/api-design-tools
npm ci --ignore-scripts
cd ../ai-coding-basics
node ../api-design-tools/node_modules/typescript/bin/tsc -p .
USE_STARTER=1 node --test case-page.test.mjs
```

`USE_STARTER=1` 让测试读取 `starter.mts` 的编译结果。编译应顺利完成，测试应有 **3 项通过、6 项失败**。找「拒绝非数组的 items」这一项，比较实际结果 `ok: true` 与预期的 `INVALID_CASE_PAGE`。回到 `starter.mts`，找出为什么一条字符串也被报告为成功。

## 2. 改好读取函数

在自己的练习副本中修改 `starter.mts`。先让函数能分辨数组 `[]` 和字符串 `"[]"`，再补齐条目及总数的检查。合法列表继续返回成功，格式错误统一返回 `INVALID_CASE_PAGE`。各字段的完整约定见[任务规格](#/part/12/d)。

如果请 AI 协助，把要改的函数、完整验收条件和这一条失败报告交给它。看改动时，重点找出哪一行检查了 `items`。需要帮助时，可阅读[类型校验教程](#/part/12/e)，或在完成后与[参考实现](labs/ai-coding-basics/case-page.mts)对照。

## 3. 重跑同一份测试

```bash
node ../api-design-tools/node_modules/typescript/bin/tsc -p . &&
  USE_STARTER=1 node --test case-page.test.mjs
```

修改完整后应有 **9 项通过**。如果结果和预期不同，确认已经重新编译、终端位于 `labs/ai-coding-basics`，并检查命令中是否带有 `USE_STARTER=1`。想单独运行参考实现，可在编译后执行 `node --test case-page.test.mjs`。

## 提交结果

交一份简短的规格、代码差异和前后两次测试结果。挑出一条失败过的用例，用一句话说明是哪个检查让它通过。使用 AI 时再写下你采纳或调整了哪一处建议，以及判断依据。 [实验文件说明](labs/ai-coding-basics/README.md)

## 选做：清空筛选

用编码 Agent 或手写，为已有 React 页面增加「清空筛选」。先记录原来的筛选结果，再确认清空后控件和接口响应都恢复。 [Web 开发专题](#/part/12/f)
