"""
真·Agent：把 mini_agent.py 里的「假大脑」换成真正的大模型（Claude）

运行前准备：
    1. pip install anthropic
    2. 去 https://console.anthropic.com 申请 API Key
    3. 设置环境变量：
         macOS / Linux:  export ANTHROPIC_API_KEY="你的key"
         Windows:        set ANTHROPIC_API_KEY=你的key
    4. python real_agent.py

和 mini_agent.py 对比着看：工具箱一模一样，循环几乎一模一样，
唯一变的是「谁来做决定」—— 从 if 规则变成了大模型。
"""

import anthropic

from mini_agent import TOOLS  # 直接复用同一个工具箱

client = anthropic.Anthropic()  # 会自动读取 ANTHROPIC_API_KEY

# 给大模型看的「工具说明书」：名字、用途、需要什么参数
# 大模型就是靠 description 来判断什么时候该用哪个工具的
TOOL_SPECS = [
    {
        "name": "get_weather",
        "description": "查询某个城市明天的天气",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "城市名，例如 上海"}},
            "required": ["city"],
        },
    },
    {
        "name": "calculator",
        "description": "计算一个数学式子，只支持 + - * / 和括号",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string", "description": "例如 368 / 4"}},
            "required": ["expression"],
        },
    },
]


def run_agent(task: str, max_steps: int = 10) -> str:
    print(f"📥 收到任务：{task}\n")
    messages = [{"role": "user", "content": task}]

    for step in range(1, max_steps + 1):
        print(f"—— 第 {step} 轮 ——")

        # ① 想：把目前为止的全部对话 + 工具说明书交给大模型
        response = client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=1024,
            tools=TOOL_SPECS,
            messages=messages,
        )
        messages.append({"role": "assistant", "content": response.content})

        # ② 大模型没有要用工具 → 说明它觉得可以直接回答了
        if response.stop_reason != "tool_use":
            answer = "".join(b.text for b in response.content if b.type == "text")
            print(f"✅ 完成！\n\n💬 最终回答：{answer}")
            return answer

        # ③ 做：大模型可能一次要用好几个工具，挨个执行
        tool_results = []
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"🧠 思考：{block.text.strip()}")
            if block.type == "tool_use":
                print(f"🔧 行动：调用 {block.name}({block.input})")
                result = TOOLS[block.name](**block.input)
                print(f"👀 观察：{result}")
                tool_results.append(
                    {"type": "tool_result", "tool_use_id": block.id, "content": result}
                )

        # ④ 看：把工具结果塞回对话里，下一轮大模型就能看到
        messages.append({"role": "user", "content": tool_results})
        print()

    return "⚠️ 步数用完了还没做完，先停下来"


if __name__ == "__main__":
    run_agent("明天在上海出门要带伞吗？顺便帮我算下 4 个人分 368 元的火锅钱，每人多少？")
