"""
最小 Agent 演示（不需要 API Key，不需要联网，只要装了 Python 就能跑）

这里的「大脑」是一个假的、写死规则的函数，用来模仿大模型的决策过程。
目的是让你看清楚 Agent 的骨架：
    工具箱（手） + 大脑（想） + 循环（一直干到完成）

想换成真正的大模型，看 real_agent.py。
"""

# ─────────────────────────────────────────────
# 第一部分：工具箱 —— Agent 的「手」
# 每个工具就是一个普通的 Python 函数
# ─────────────────────────────────────────────

def get_weather(city: str) -> str:
    """查天气（这里是假数据，真实场景会去调天气网站的接口）"""
    fake_data = {
        "上海": "明天小雨，18~22℃，降水概率 80%",
        "北京": "明天晴，5~15℃，降水概率 0%",
    }
    return fake_data.get(city, "没查到这个城市的天气")


def calculator(expression: str) -> str:
    """计算器：算一个数学式子"""
    try:
        # 只允许数字和加减乘除，防止乱执行代码
        allowed = set("0123456789+-*/(). ")
        if not set(expression) <= allowed:
            return "式子里有不认识的符号"
        value = round(eval(expression), 2)
        return str(int(value)) if value == int(value) else str(value)
    except Exception as e:
        return f"算错了：{e}"


# 把工具登记到「工具箱」里，大脑只能用这里面有的工具
TOOLS = {
    "get_weather": get_weather,
    "calculator": calculator,
}


# ─────────────────────────────────────────────
# 第二部分：大脑 —— 决定下一步做什么
# 真实的 Agent 里，这一步是交给大模型的（见 real_agent.py）
# 这里用几条 if 规则「假装」是大模型，方便你看懂流程
# ─────────────────────────────────────────────

def fake_brain(history: list) -> dict:
    """
    看一遍到目前为止发生的所有事情（history），
    然后决定：是要「调用工具」，还是「直接给出最终答案」。
    """
    done_tools = [h["tool"] for h in history if h["role"] == "tool"]

    if "get_weather" not in done_tools:
        return {
            "thought": "用户问要不要带伞，我不知道明天天气，得先查一下。",
            "action": "get_weather",
            "input": "上海",
        }

    if "calculator" not in done_tools:
        return {
            "thought": "天气查到了。用户还要算 4 个人分 368 元，我心算容易错，用计算器。",
            "action": "calculator",
            "input": "368 / 4",
        }

    weather = next(h["result"] for h in history if h.get("tool") == "get_weather")
    money = next(h["result"] for h in history if h.get("tool") == "calculator")
    return {
        "thought": "两件事都有结果了，可以回答用户了。",
        "action": "finish",
        "input": f"上海{weather}，记得带伞 ☔；火锅钱每人 {money} 元。",
    }


# ─────────────────────────────────────────────
# 第三部分：循环 —— Agent 和普通聊天机器人最大的区别
# 想 → 做 → 看结果 → 再想 …… 直到任务完成
# ─────────────────────────────────────────────

def run_agent(task: str, max_steps: int = 5) -> str:
    print(f"📥 收到任务：{task}\n")
    history = [{"role": "user", "content": task}]

    for step in range(1, max_steps + 1):
        print(f"—— 第 {step} 轮 ——")

        # ① 想：让大脑决定下一步
        decision = fake_brain(history)
        print(f"🧠 思考：{decision['thought']}")

        # ② 如果大脑说「完成了」，就退出循环
        if decision["action"] == "finish":
            print(f"✅ 完成！\n\n💬 最终回答：{decision['input']}")
            return decision["input"]

        # ③ 做：从工具箱里拿出工具来用
        tool = TOOLS[decision["action"]]
        print(f"🔧 行动：调用 {decision['action']}({decision['input']!r})")
        result = tool(decision["input"])

        # ④ 看：把结果记下来，下一轮大脑就能看到
        print(f"👀 观察：{result}\n")
        history.append({"role": "tool", "tool": decision["action"], "result": result})

    # 安全阀：防止 Agent 永远停不下来
    return "⚠️ 步数用完了还没做完，先停下来"


if __name__ == "__main__":
    run_agent("明天在上海出门要带伞吗？顺便帮我算下 4 个人分 368 元的火锅钱，每人多少？")
