# 案例列表校验

配合教材第12讲。用同一组输入比较 TypeScript 类型断言和运行时检查。所有输入由测试文件提供，练习无需启动 API、连接数据库或调用模型。

从课程根目录执行。使用 Node.js 20.18 或以上版本。编译器沿用第5讲已锁定的 TypeScript 依赖。

```bash
cd labs/api-design-tools
npm ci --ignore-scripts
cd ../ai-coding-basics
node ../api-design-tools/node_modules/typescript/bin/tsc -p .
node --test case-page.test.mjs
```

已安装第5讲依赖时可跳过安装。在 Bash 或 Zsh 中运行 `USE_STARTER=1 node --test case-page.test.mjs` 切换到教学起点，预期出现 6 项失败。默认参考实现应通过 9 项测试。`dist/` 是编译输出，修改源文件后重新编译。

| 文件 | 用途 |
|---|---|
| `starter.mts` | 能通过类型检查的起点，直接使用类型断言 |
| `case-page.mts` | 参考实现，返回可区分的成功或数据错误 |
| `case-page.test.mjs` | 共用 9 项测试，覆盖正常、空、分页与无效输入 |

在自己的练习副本中改进 `starter.mts`，用同一组用例复验。参考实现只对传入的列表数据做检查，接入页面时还需处理 HTTP 失败、JSON 解析失败和界面提示。
