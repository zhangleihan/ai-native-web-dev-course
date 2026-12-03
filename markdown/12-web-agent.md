# 用编码 Agent 改一个 Web 功能

第4讲用氛围编程快速做出页面。现在页面已有 React 状态和真实 API，试着只改一个行为。案例库的筛选区有关键词、行业和难度三个输入。只想恢复全部案例时，需要逐项清空。本节用编码 Agent 在已有代码里增加「清空筛选」，从定位状态一直做到浏览器验收。

Stanford CS146S 把可执行的规格与人的审查纳入编码 Agent 的开发流程。Stanford CS193V 的小项目把 Web 页面、数据库、代码评审和测试放在同一项作业中。本课将任务缩小到一个可观察的改动，先在本机完成。 [Stanford CS146S](https://themodernsoftware.dev/) · [Stanford CS193V 小项目](https://web.stanford.edu/class/archive/cs/cs193v/cs193v.1272/project/miniproject/)

## 1. 先看现在怎么工作

在自己的练习副本中，从课程根目录运行以下命令。需要 Node.js 20.18 或以上版本。已经安装过依赖时可跳过第一条 npm 命令。

```bash
cd labs/course-lab
npm ci --ignore-scripts
node scripts/init-env.mjs
npm run dev
```

用默认内存模式打开 [案例库](http://127.0.0.1:3001)。本题只读公开案例，打开页面就能开始。先把行业选成「零售」、难度选成「入门」，等待页面提示「没有匹配的案例」。网络面板中，列表请求返回 200 和空数组。这是合法查询，下一步要让用户更容易回到全部案例。查看网络请求时只记录方法、路径和响应结果。

## 2. 先请 Agent 读代码，再让它改

**编码 Agent**在开发环境里帮你读文件、改代码和运行检查。先请它找出筛选状态和请求代码，等你确认方案之后再授权修改。读到 [client/main.jsx](labs/course-lab/client/main.jsx) 时，找出 `kw`、`industry`、`difficulty` 以及依赖它们的 `useEffect`。把这三个状态还原为空字符串，已有的 Effect 会重新查询列表，无需另写请求。 [MIT Missing Semester · Agentic Coding](https://missing.csail.mit.edu/2026/agentic-coding/)

可以把下面的任务给自己选用的编码 Agent。也可以手写同样的改动。

```text
请先阅读 labs/course-lab/client/main.jsx，找出筛选状态和查询列表的 Effect，
说明如何复用已有查询。等我检查方案后，再改这个文件。

在筛选区旁边加入「清空筛选」。点击后清空关键词，将行业和难度恢复为「全部」。
三个条件都为空时，按钮不可用。沿用原有请求和页面样式。
保留「刷新案例」和现有 API。改完后运行 npm run build，
列出改动位置，并说明哪些验收仍需浏览器确认。
```

如果方案里另加了一次 `fetch`，先问它为什么不复用 Effect。检查方案时只需聚焦「清空状态后谁来发请求」这一处。协作使用样本数据，Agent 的文件和命令权限限制在练习副本内。

## 3. 对照最小改法

在 `App` 内增加一个事件处理函数，复用原有的状态更新函数。

```jsx
function clearFilters() {
  setKw('');
  setIndustry('');
  setDifficulty('');
}
```

在 `className="filters"` 的区域中，把按钮放在三个筛选控件后面。

```jsx
<button type="button" className="secondary"
        onClick={clearFilters} disabled={!kw && !industry && !difficulty}>
  清空筛选
</button>
```

查看 `git diff -- labs/course-lab/client/main.jsx`，确认改动只涉及状态和按钮。若开发服务仍在运行，在另一个终端进入 `labs/course-lab`，执行 `npm run build` 并刷新网页。自查时再运行 `npm run check`，让已有的测试和构建跑一遍。

## 4. 在浏览器里验收

| 操作 | 应看到的结果 |
|---|---|
| 首次进入，三个筛选项都为空 | 按钮不可用，可看到「链路中断」和「订单延迟」 |
| 输入「链路」，选「零售」和「入门」 | 没有匹配的案例，按钮可用 |
| 点击「清空筛选」 | 三个控件恢复默认值，两条案例重新出现 |
| 看清空后的列表请求 | `GET /api/cases` 成功，`kw`、`industry`、`difficulty` 的值均为空 |

可以请同伴或开一个新的 Agent 会话做只读复查。把任务说明、代码差异和这张表交给审查者，请它逐项指出依据和仍需实测的部分，先记问题再修改。CMU 15-114 的公开作业也把实现与复查分开，本课只用一份验收表练这一步。 [CMU 15-114 · Build Your Own Agent Toolkit](https://www.cs.cmu.edu/~113/hw8.html)

如果按钮能点、列表却没恢复，先看控件值，再看网络请求。构建通过说明页面编译成功，最后两行要在浏览器中确认。请同伴只看任务「恢复全部案例」，观察他能否找到按钮。记录一次需要修正的地方，再用同样步骤复验。Stanford CS193V 的前端检查点也让同伴直接完成用户任务，并用观察结果改进界面。 [Stanford CS193V 前端检查点](https://web.stanford.edu/class/archive/cs/cs193v/cs193v.1272/project/checkpoint-2/frontend)

交付记录写三行即可。第一行是你给 Agent 或自己写的任务，第二行是你审查过的一处代码，第三行是这次页面和请求的实际结果。 [CMU 15-113 · Creative Web App](https://www.cs.cmu.edu/~113/project2.html)

这一讲用 Agent **开发网页**。第14讲再把一个能提出工具调用的 Agent **做进网页应用**，并让服务端决定哪些操作可以执行。 [第14讲](#/part/14)
