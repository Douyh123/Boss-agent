"""Boss直聘 Agent 启动入口。"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))

from langchain_core.messages import HumanMessage
from boss_agent import build_agent


def main():
    print("=" * 50)
    print("  Boss直聘求职助手 已启动")
    print("=" * 50)
    print("\n功能介绍：")
    print("  搜索岗位：输入「搜杭州的Python岗位」")
    print("  岗位详情：输入「看第1条」")
    print("  简历建议：输入「简历建议」或粘贴简历内容")
    print("  投递岗位：输入「投递第1条」")
    print("  退出：输入 exit/quit/退出")
    print("-" * 50)

    # 从环境变量读取配置
   
    # ZHIPU_API_KEY = os.getenv("ZHIPUAI_API_KEY")
    # api_key= os.getenv("ZHIPUAI_API_KEY")   
    model =  "doubao-seed-2-0-code-preview-260215" #选择自己的模型
    api_key=os.getenv("HUOSHAN_API_KEY")   #从环境变量读取api_key,如果不想配置到环境变量，可以直接在代码里写死，但不推荐
    base_url="https://ark.cn-beijing.volces.com/api/v3"
    print(api_key[:4]+"..." if api_key else "未设置")

    print(f"\n模型: {model}")
    # if base_url:
    #     print(f"API: {base_url}")

    agent = build_agent(model=model, api_key=api_key, base_url=base_url)

    # 对话历史
    messages = []

    while True:
        try:
            user_input = input("\n用户: ").strip()
            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit", "退出"):
                print("\n再见！祝你求职顺利！")
                break

            print("\n思考中...")
            messages.append(HumanMessage(content=user_input))
            result = agent.invoke({"messages": messages})
            messages = result["messages"]

            # 取最后一条 AI 回复
            reply = messages[-1].content
            print(f"\n🤖助手: {reply}")

        except KeyboardInterrupt:
            print("\n\n再见！")
            break
        except Exception as e:
            print(f"\n出错了: {e}")
            print("请重试或输入 exit 退出")


if __name__ == "__main__":
    main()
