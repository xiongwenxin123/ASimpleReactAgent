from openai import OpenAI
from config import Config

class LLMClient:
    """
    LLM 客户端类，用于与大语言模型服务（如 SiliconFlow）进行交互。
    封装了 OpenAI SDK 的调用。
    """
    def __init__(self):
        """
        初始化 LLM 客户端，从配置中读取 API 密钥、Base URL 和模型名称。
        """
        self.client = OpenAI(
            api_key=Config.SILICONFLOW_API_KEY,
            base_url=Config.SILICONFLOW_BASE_URL
        )
        self.model = Config.SILICONFLOW_MODEL

    def chat(self, prompt: str, system_prompt: str = "You are a helpful assistant.") -> str:
        """
        发送聊天补全请求给 LLM。
        
        参数:
            prompt (str): 用户的提示词输入。
            system_prompt (str, optional): 系统提示词，用于设定 AI 的行为模式。默认为 "You are a helpful assistant."。
            
        返回:
            str: LLM 的响应内容。如果出错，返回错误信息。
        """
        try:
            # 创建聊天补全请求
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                stream=False  # 不使用流式输出
            )
            # 提取并返回响应内容
            return response.choices[0].message.content
        except Exception as e:
            print(f"调用 LLM 时发生错误: {e}")
            return f"Error: {e}"

if __name__ == "__main__":
    # 测试 LLM 客户端
    llm = LLMClient()
    response = llm.chat("你好，给我讲个笑话。")
    print(response)
