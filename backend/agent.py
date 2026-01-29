from llm_client import LLMClient
from tools import AVAILABLE_TOOLS
import re
from datetime import datetime

class ReActAgent:
    """
    ReAct (Reasoning + Acting) Agent 实现。
    该 Agent 能够通过 "思考-行动-观察" 的循环来解决问题。
    它会根据上下文自动注入当前时间，并根据问题类型选择合适的工具。
    """
    def __init__(self):
        self.llm = LLMClient()
        self.tools = AVAILABLE_TOOLS
        self.max_steps = 10  # 最大交互轮数，防止无限循环
        self.chat_history = [] # 保存多轮对话的历史记录

    def _get_current_time_str(self):
        """获取格式化的当前系统时间字符串"""
        now = datetime.now()
        return now.strftime("%Y年%m月%d日 %H点%M分")

    def _build_system_prompt(self):
        """构建系统提示词，包含工具描述和 ReAct 协议说明"""
        tool_desc = "\n".join([f"- {t.name}: {t.description}" for t in self.tools.values()])
        return f"""You are a smart assistant that can use tools to answer questions.
You have access to the following tools:
{tool_desc}

PROTOCOL:
1. ANALYZE the user's request. 
   - Is it a REAL-TIME query (e.g., weather, stocks, current events)? If YES, use `web_search` or specific tools.
   - Is it a STATIC/HISTORICAL query? If YES, use `web_search`.
2. THINK about which tool to use next.
3. ACT by calling a tool.
4. OBSERVE the output.
5. REPEAT until you have enough information to answer.
6. Return the Final Answer.

IMPORTANT: 
- Current time is ALREADY provided in the user's message. You do NOT need to ask for it or call a tool to get it.
- After generating "Action Input: ...", STOP immediately. Do NOT generate "Observation: ...". The system will provide the observation.
- Only generate one Action at a time.
- **FINAL ANSWER RULE**: Your Final Answer must strictly address the user's question. 
  - Filter out irrelevant search snippets (e.g., outdated future predictions, ads, or unrelated context).
  - Synthesize the information to provide a clean, direct, and accurate response.
  - If the user asks for a specific fact (e.g., age), calculate it based on the birth date and current time if needed, and answer directly.

FORMAT:
Thought: <your reasoning>
Action: <tool_name>
Action Input: <tool_arguments>
Observation: <tool_output>
... (repeat Thought/Action/Observation)
Thought: I have enough information.
Final Answer: <your final answer>

EXAMPLES:
User: 当前时间是2023年10月27日 10点00分。What is the weather in Beijing?
Thought: This is a real-time query. I have the current time from the context. I will use the search tool to find the weather.
Action: web_search
Action Input: Beijing weather forecast
Observation: ... (search results contain weather info and some ads) ...
Thought: The search results indicate it is sunny with 25°C. I will ignore the ads.
Final Answer: As of 2023-10-27, the weather in Beijing is Sunny with a temperature of 25°C.

User: 当前时间是2026年01月29日 10点00分。特朗普多少岁了？
Thought: This requires knowing Trump's birth date and calculating his age relative to the current date (2026-01-29).
Action: web_search
Action Input: Donald Trump birth date
Observation: ... (snippets mention he was born on June 14, 1946. Some snippets mention the 2024 election or 2025 inauguration) ...
Thought: He was born on June 14, 1946. The current date is January 29, 2026. 
Age calculation: 2026 - 1946 = 80. Since Jan 29 is before June 14, he has not had his birthday in 2026 yet. So he is 79 years old.
I will exclude the 2024 election info as it is irrelevant to the specific question about age.
Final Answer: 特朗普出生于1946年6月14日，截止当前时间（2026年1月29日），他79岁。
"""

    def run(self, query: str):
        """
        执行 Agent 主循环。
        
        Args:
            query (str): 用户的原始问题
            
        Returns:
            str: 最终答案
        """
        # 1. 注入当前时间到上下文
        current_time_str = self._get_current_time_str()
        context_query = f"当前时间是{current_time_str}。{query}"
        
        # 当前轮次的思考链（Scratchpad）
        self.scratchpad = [f"User: {context_query}"]
        print(f"Agent received query: {context_query}")
        
        step = 0
        while step < self.max_steps:
            # 构建当前的 Prompt：历史对话 + 当前轮次的思考链 + "Thought:" 引导词
            # 将多轮对话历史和当前轮次的思考链拼接
            full_context = self.chat_history + self.scratchpad
            prompt_content = "\n".join(full_context) + "\nThought:"
            
            try:
                # 调用 LLM 获取思考或行动
                response = self.llm.chat(prompt_content, system_prompt=self._build_system_prompt())
            except Exception as e:
                print(f"LLM Error: {e}")
                return "Error during LLM interaction."

            # 处理响应格式，确保以 "Thought:" 开头
            response = response.strip()
            if not response.startswith("Thought:"):
                full_response = "Thought: " + response
            else:
                full_response = response
            print(f"\nStep {step+1}:")
            print(full_response)
            
            # 解析 LLM 的响应，查找 Action
            action_regex = r"Action:\s*(.*?)\nAction Input:\s*(.*)"
            match = re.search(action_regex, full_response, re.DOTALL)
            
            if match:
                tool_name = match.group(1).strip()
                tool_input_raw = match.group(2).strip()
                
                # 处理 LLM 可能产生的幻觉 (Hallucination)，即自己生成了 Observation 或 Final Answer
                if "Observation:" in tool_input_raw:
                    tool_input = tool_input_raw.split("Observation:")[0].strip()
                    # 截断历史记录，避免存入幻觉内容
                    valid_response = full_response.split("Observation:")[0].strip()
                    self.scratchpad.append(valid_response)
                elif "Final Answer:" in tool_input_raw:
                    tool_input = tool_input_raw.split("Final Answer:")[0].strip()
                    valid_response = full_response.split("Final Answer:")[0].strip()
                    self.scratchpad.append(valid_response)
                else:
                    tool_input = tool_input_raw
                    self.scratchpad.append(full_response)

                # 执行工具调用
                if tool_name in self.tools:
                    print(f"  -> Executing {tool_name} with input '{tool_input}'")
                    try:
                        observation_result = self.tools[tool_name].execute(tool_input)
                    except Exception as e:
                        observation_result = f"Error: {e}"
                else:
                    observation_result = f"Error: Tool '{tool_name}' not found. Available tools: {list(self.tools.keys())}"
                
                # 将观察结果添加到当前轮次的思考链
                observation_str = f"Observation: {observation_result}"
                print(f"  -> Observation obtained ({len(str(observation_result))} chars).")
                self.scratchpad.append(observation_str)
                step += 1
                continue # 进入下一轮循环

            # 如果没有 Action，检查是否已经生成了 Final Answer
            if "Final Answer:" in full_response:
                self.scratchpad.append(full_response)
                final_answer = full_response.split("Final Answer:", 1)[1].strip()
                
                # 将本轮对话完成后的问答对加入到全局历史记录中，用于支持多轮对话
                self.chat_history.append(f"User: {context_query}")
                self.chat_history.append(f"Assistant: {final_answer}")
                
                return final_answer
            
            # 既没有 Action 也没有 Final Answer，可能是模型卡住了，给予提示
            print("  -> No Action or Final Answer found. Nudging...")
            self.scratchpad.append(full_response)
            self.scratchpad.append("Observation: You did not provide an Action or Final Answer. Please continue.")
            step += 1
            
        return "Agent reached maximum steps without a final answer."
