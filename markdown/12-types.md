# 读懂 TypeScript 校验

## 编译器能检查哪些值

难度字段只允许三种字符串。把已知的错误值直接写入代码时，TypeScript 能在编译时指出问题。

```typescript
type Difficulty = 'beginner' | 'intermediate' | 'advanced';
const difficulty: Difficulty = 'easy'; // 编译时会报错
```

而 API 响应要等程序运行后才到达。先用 `unknown` 接住它，表示「我已经拿到了一个值，还没确认它是什么」。在检查之前，编译器会阻止直接读取它的属性。写成 `raw as CasePage` 时，编译器会采信这个断言，但运行时的 `raw` 还是原来的值。 [TypeScript 类型断言](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions)

## 让代码一步一步认识数据

打开参考实现，从 `readCasePage` 读起。函数每确认一件事，就可以安全地做下一步。 [参考实现](labs/ai-coding-basics/case-page.mts)

| 顺序 | 要确认的事 | 确认后能做什么 |
|---|---|---|
| 1 | 输入是对象，排除 `null` 和数组 | 读取 `items` 和 `total` |
| 2 | `items` 是数组，且每条记录字段符合约定 | 按案例列表使用这些记录 |
| 3 | `total` 是安全整数，且至少等于本页条数 | 显示与当前页相符的查询总数 |

其中 `isCaseSummary(value): value is CaseSummary` 是一个**类型谓词**。函数判断值符合条件并返回 `true` 时，编译器在相应分支里会把它看作 `CaseSummary`。这叫**类型收窄**，即从较宽泛的类型缩小到当前分支有把握的类型。要让这个结论可靠，函数体必须实际检查编号、标题和难度。测试里的非法条目用来核对这几行代码。 [TypeScript 类型收窄](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#using-type-predicates)

## 用校验结果选择页面状态

下面是接入界面时的写法。`showList` 和 `showError` 代指页面已有的显示逻辑。

```typescript
const result = readCasePage(raw);
if (result.ok) {
  showList(result.page);
} else {
  showError(result.code);
}
```

成功结果有 `page`，失败结果有 `code`。两种结果由共同的 `ok` 字段区分，TypeScript 把这种写法称为**可辨识联合类型**。因此在成功分支里可以直接读取 `page`，并由界面根据 `items.length` 显示列表或空状态。 [TypeScript 可辨识联合类型](https://www.typescriptlang.org/docs/handbook/2/narrowing.html#discriminated-unions)

练习用手写检查把每一条规则摊开。项目字段较多时，可以沿用已有 JSON Schema 做运行时校验。第5讲从 OpenAPI 生成的 `api.d.ts` 用于编译检查，仍需选择实际运行的数据校验方法。 [OpenAPI 与接口自动化](#/part/5/g)
