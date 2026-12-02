# 亲手跑一个最小的 Agent：一百来行代码，看它一圈圈动起来

> 📚 系列 [《写给普通人的 AI Agent 入门》](./README.md) 第 2 篇　｜　⏱ 约 10 分钟　｜　🧑‍🎓 不会写代码也能跟着跑
> ⬅️ 上一篇：[Agent 到底是什么？](./01-what-is-agent.md)

---

[上一篇](./01-what-is-agent.md#formula)讲了 Agent 的公式：**大模型 + 工具 + 循环**。道理懂了，但总觉得隔着一层？这篇不讲道理，直接动手。

先放结论：**Agent 的代码骨架简单到出乎意料，就是一个 `for` 循环，里面反复做三件事：问大脑、用工具、记结果。**

下面先带你把代码跑起来，再把它拆成三块逐一讲，然后换上真正的大模型，最后留一个五分钟就能做完的小作业。

### 目录

- [一、先跑起来：不用 API Key，3 分钟搞定](#part-1)
- [二、拆开看看：代码就三块](#ch2)
- [三、换上真正的大脑](#part-2)
- [四、动手小作业](#ch4)
- [五、本篇小结 · 下一篇预告](#ch5)

---

<a id="part-1"></a>

## 一、先跑起来：不用 API Key，3 分钟搞定

### 准备工作（3 分钟）

1. 电脑上装好 Python 3（没装的话去 [python.org](https://www.python.org/downloads/) 下载，安装时勾选「Add to PATH」）
2. 下载本仓库里的 [`code/mini_agent.py`](./code/mini_agent.py)
3. 打开终端（Windows 叫「命令提示符」，Mac 叫「终端」），进入文件所在的文件夹，输入：

```bash
python mini_agent.py
```

> Mac 上如果提示找不到 `python`，就把命令换成 `python3`。

### 运行效果

```
📥 收到任务：明天在上海出门要带伞吗？顺便帮我算下 4 个人分 368 元的火锅钱，每人多少？

—— 第 1 轮 ——
🧠 思考：用户问要不要带伞，我不知道明天天气，得先查一下。
🔧 行动：调用 get_weather('上海')
👀 观察：明天小雨，18~22℃，降水概率 80%

—— 第 2 轮 ——
🧠 思考：天气查到了。用户还要算 4 个人分 368 元，我心算容易错，用计算器。
🔧 行动：调用 calculator('368 / 4')
👀 观察：92

—— 第 3 轮 ——
🧠 思考：两件事都有结果了，可以回答用户了。
✅ 完成！

💬 最终回答：上海明天小雨，18~22℃，降水概率 80%，记得带伞 ☔；火锅钱每人 92 元。
```

是不是和[上一篇慢放的过程](./01-what-is-agent.md#step-1)一模一样？🎉

---

<a id="ch2"></a>

## 二、拆开看看：代码就三块

整个文件就三块，正好对应公式里的三样东西：

```mermaid
flowchart LR
    subgraph 工具箱["🖐 工具箱（手）"]
        T1["get_weather 查天气"]
        T2["calculator 计算器"]
    end
    B["🧠 大脑<br/>决定下一步"] -->|"我要用 XX 工具"| 工具箱
    工具箱 -->|"结果是 XX"| L["🔁 循环<br/>把结果记下来<br/>再问大脑"]
    L --> B
```

<a id="step-tools"></a>

### 🖐 第 1 块：工具箱

```python
def get_weather(city):
    """查天气"""
    ...

def calculator(expression):
    """计算器"""
    ...

TOOLS = {
    "get_weather": get_weather,
    "calculator": calculator,
}
```

**工具就是普通的函数。** 没有任何魔法。

`TOOLS` 就像一个工具箱清单，大脑只能用清单上有的东西。想让 Agent 会发邮件？写一个 `send_email` 函数放进来就行。

<a id="step-brain"></a>

### 🧠 第 2 块：大脑

```python
def fake_brain(history):
    if 还没查天气:
        return 「我要用 get_weather，参数是 上海」
    if 还没算钱:
        return 「我要用 calculator，参数是 368 / 4」
    return 「做完了，最终答案是 ……」
```

（上面是简化写法，完整代码见 [`mini_agent.py`](./code/mini_agent.py)）

大脑每次只做一件事：**看一遍到目前为止发生了什么，然后决定下一步**。
它的输出只有两种：

- 「我要用某个工具」→ 继续干
- 「做完了」→ 交差

> ⚠️ 这里的大脑是**假的**，是我用 `if` 规则写死的，只会处理这一道题。
> 真正的 Agent 里，这一步交给大模型。它能理解**任何**问题，自己判断该用哪个工具，[第三章](#part-2)就会换上真的。

<a id="step-loop"></a>

### 🔁 第 3 块：循环（最核心的部分）

```python
for step in range(1, max_steps + 1):
    decision = fake_brain(history)          # ① 想

    if decision["action"] == "finish":     # ② 做完了就退出
        return decision["input"]

    tool = TOOLS[decision["action"]]
    result = tool(decision["input"])       # ③ 做

    history.append(result)                 # ④ 看：记下结果，下一轮大脑就能看到
```

就这么几行，Agent 的灵魂全在这里：

| 代码 | 对应[上一篇](./01-what-is-agent.md#loop)的 |
|---|---|
| `fake_brain(history)` | 🧠 想 |
| `tool(...)` | 🔧 做 |
| `history.append(result)` | 👀 看（把结果记住） |
| `for ... in range(max_steps)` | 🔁 一圈一圈转 |
| `if ... == "finish": return` | ✅ 判断做完了 |

<details>
<summary>🤔 点开看：为什么要设 <code>max_steps</code>（最多转几圈）？</summary>

<br>

这是给 Agent 装的**安全阀**。

真实的大模型偶尔会「卡住」，比如工具一直报错，它就一直重试，永远停不下来。每转一圈都要花钱、花时间，所以必须设一个上限：超过了就强制停下。

几乎所有正经的 Agent 产品都有这个机制。

</details>

<details>
<summary>🤔 点开看：<code>history</code> 为什么这么重要？</summary>

<br>

大模型本身**没有记忆**，每次调用它都是一张白纸。

所以我们必须把「用户说了什么、用过哪些工具、得到了什么结果」全部记在 `history` 里，每一轮都完整地交给它看。它看到「天气已经查过了」，才不会重复去查。

这其实就是 Agent 的「短期记忆」，后面会专门写一篇来聊。

</details>

---

<a id="part-2"></a>

## 三、换上真正的大脑

假大脑只会做一道题。换成真正的大模型之后，同一套代码就能处理各种各样的问题。

完整代码在 [`code/real_agent.py`](./code/real_agent.py)，和 `mini_agent.py` 对比着看，你会发现：

- ✅ **工具箱**：一模一样（直接复用）
- ✅ **循环**：几乎一模一样
- 🔄 **大脑**：从 `if` 规则换成了调用 Claude 的接口

### 多了一样东西：工具说明书

真正的大模型不知道你的工具是干嘛的，所以要给它一份「说明书」：

```python
{
    "name": "get_weather",
    "description": "查询某个城市明天的天气",      # ← 大模型靠这句话判断什么时候该用
    "input_schema": {                           # ← 告诉它需要传什么参数
        "type": "object",
        "properties": {"city": {"type": "string"}},
        "required": ["city"],
    },
}
```

**`description` 写得好不好，直接决定 Agent 聪不聪明。** 写得含糊，它就容易用错工具。

### 真实的一来一回长这样

```mermaid
sequenceDiagram
    participant 你的程序
    participant 大模型
    你的程序->>大模型: 任务 + 工具说明书
    大模型-->>你的程序: 我要用 get_weather(city="上海")
    Note over 你的程序: 真正去执行 get_weather
    你的程序->>大模型: 结果：明天小雨
    大模型-->>你的程序: 我要用 calculator("368/4")
    Note over 你的程序: 真正去执行 calculator
    你的程序->>大模型: 结果：92
    大模型-->>你的程序: 最终回答：要带伞，每人 92 元
```

看到了吗？**大模型从头到尾没有亲自查天气、亲自算数**，它只是不停地「下指令」，真正干活的是你的程序。这就是[上一篇](./01-what-is-agent.md#tools)说的「工具调用」。

### 怎么运行真·Agent

> 这一步需要一个 Claude 的 API Key（按调用量付费）。如果只是想理解原理，看懂上面的图就够了，可以跳过。

```bash
pip install anthropic
export ANTHROPIC_API_KEY="你的key"      # Windows 用：set ANTHROPIC_API_KEY=你的key
python real_agent.py
```

API Key 可以在 [Anthropic 控制台](https://console.anthropic.com) 申请。工具调用的完整说明见 [Claude 官方文档（中文）](https://platform.claude.com/docs/zh-CN/agents-and-tools/tool-use/overview)。

> 💡 用其他大模型（比如 OpenAI、DeepSeek、通义千问）也完全可以，它们都支持类似的工具调用功能，只是接口写法略有不同，**循环的思路是一样的**。

---

<a id="ch4"></a>

## 四、动手小作业

试试给 `mini_agent.py` 加一个新工具，比如「查汇率」：

1. 写一个函数 `get_exchange_rate(currency)`，返回一个假汇率
2. 把它加进 `TOOLS` 工具箱
3. 修改 `fake_brain`，让它在合适的时候调用这个新工具

做完你会发现：**给 Agent 加能力，就是往工具箱里加函数。** 这正是 Agent 好扩展的原因。

---

<a id="ch5"></a>

## 五、本篇小结

1. Agent 的代码骨架就三块：**工具箱、大脑、循环**
2. 工具就是普通函数，大脑只负责「下指令」，真正执行的是程序
3. 循环里每一轮都要把结果记进 `history`，因为大模型本身没有记忆
4. 一定要设 `max_steps`，防止 Agent 停不下来
5. 从假大脑换成真大模型，只需要换「做决定」的那一步，再加一份工具说明书

---

### ➡️ 下一篇（筹备中）

现在 Agent 只有两个简单的工具。真实世界里，Agent 要连接日历、邮箱、数据库、浏览器…… 这么多工具是怎么接进来的？

下一篇聊：**工具：AI 是怎么「用手」的**，顺便讲讲最近很火的 MCP 是什么。

👉 回到 [系列目录](./README.md)

---

### 🔗 参考资料

- [Claude 工具使用文档（中文）](https://platform.claude.com/docs/zh-CN/agents-and-tools/tool-use/overview)：工具调用的官方说明
- [Building effective agents｜Anthropic](https://www.anthropic.com/engineering/building-effective-agents)：里面提到，做得最成功的团队往往没用复杂框架，建议先直接调用大模型接口，很多模式几行代码就能实现（英文）
- [ReAct 论文｜arXiv](https://arxiv.org/abs/2210.03629)：本文「想 → 做 → 看」循环的理论出处

---

> 跑通了吗？欢迎在 Issues 里晒出你的运行截图，或者告诉我卡在了哪一步 🙌
