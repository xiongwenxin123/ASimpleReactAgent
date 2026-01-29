import os
from dotenv import load_dotenv

# 加载 .env 文件中的环境变量
load_dotenv()

class Config:
    """
    配置类，用于集中管理应用程序的配置信息，如 API 密钥和 URL。
    """
    # PPIO 搜索 API 的配置
    PPIO_API_KEY = os.getenv("PPIO_API_KEY")
    PPIO_SEARCH_URL = os.getenv("PPIO_SEARCH_URL")
    
    # SiliconFlow LLM API 的配置
    SILICONFLOW_API_KEY = os.getenv("SILICONFLOW_API_KEY")
    SILICONFLOW_BASE_URL = os.getenv("SILICONFLOW_BASE_URL")
    SILICONFLOW_MODEL = os.getenv("SILICONFLOW_MODEL")

    # 验证必要的环境变量是否存在
    if not PPIO_API_KEY:
        raise ValueError("在环境变量中未找到 PPIO_API_KEY")
    if not SILICONFLOW_API_KEY:
        raise ValueError("在环境变量中未找到 SILICONFLOW_API_KEY")
