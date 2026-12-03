# 任务规格与代码审查

## 先给出输入和结果

假设 AI 收到一句「帮我修一下案例列表」。它可能改界面提示，也可能改接口，还可能把坏数据当成空列表直接返回。实际要修的是读取函数，所以先把文件、行为和验收样本写在一起。

```text
修改 labs/ai-coding-basics/starter.mts 中的 readCasePage。
函数接收已经解析的 JSON，保留参数类型 unknown 和返回类型 CasePageResult。
有效输入返回 { ok: true, page: { items, total } }。
无效输入返回 { ok: false, code: 'INVALID_CASE_PAGE' }。

字段规则
- 输入须为 JSON 对象，items 须为数组。
- 每条记录包括非空白字符串 id、title，以及 beginner、intermediate、advanced 之一的 difficulty。
- total 须为安全整数，且不小于本页记录数。
- 响应可以带额外字段。以已有用例为准核对这些规则。

验证
保留 case-page.test.mjs，修改前后都用它检查。
从终端保留一个错误输入和一个正常输入的实际结果。
```

`total` 是查询的总条数。例如查询一共匹配 12 条，当前页只有 1 条，仍应成功。如果本页有 1 条而总数是 0，两者才对不上。把这样的边界写进任务，比「保证 total 合法」更容易确认实现是否正确。

| 样本 | 预期 |
|---|---|
| `{ "items": [], "total": 0 }` | 成功并保留空结果 |
| 当前页 1 条、总数 12 | 成功并保留总数 |
| `{ "items": "[]", "total": 0 }` | 格式错误 |
| 某条案例的难度为 `easy` | 格式错误 |
| 当前页 1 条、总数 0 | 格式错误 |

## 找出实际改了哪些文件

修改前先看一遍文件状态，在自己的练习副本里保留一个可比较的版本。修改后在仓库根目录执行以下命令。

```bash
git status --short
git diff --stat
git diff -- labs/ai-coding-basics/starter.mts
git diff --cached -- labs/ai-coding-basics
```

`git diff` 查看未暂存的差异，`git diff --cached` 查看已暂存的差异。如果文件是新建的，先用 `git status` 找到它，再打开阅读。 [Git diff](https://git-scm.com/docs/git-diff)

核对下面三件事。

1. **代码有没有检查原来的问题？** 找到数组判断，再核对它怎样处理字符串。
2. **正常数据还读得出来吗？** 空数组和分页总数都应保留。运行原有测试，确认用例也没有被改成接受错误结果。
3. **改动都和任务有关吗？** 如果增加了依赖或改了其他文件，检查这些改动是否有必要。查看修改者报告的命令，再从自己的终端重跑。

验收记录可以这样写。「`items` 为字符串时，原函数返回成功。修改后数组检查拒绝它，测试通过。合法空列表仍返回成功。」用公开代码和脱敏样本协作，把口令和真实用户记录留在本地受控环境中。
