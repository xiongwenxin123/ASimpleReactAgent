from typing import Any, Callable, Dict, List
from search_client import search_web

class Tool:
    """
    工具基类，用于封装具体的工具函数，使其具有统一的执行接口。
    """
    def __init__(self, name: str, description: str, func: Callable):
        """
        初始化工具。
        
        参数:
            name (str): 工具名称，LLM 将使用此名称调用工具。
            description (str): 工具描述，告知 LLM 工具的功能和使用场景。
            func (Callable): 实际执行的函数。
        """
        self.name = name
        self.description = description
        self.func = func

    def execute(self, *args, **kwargs):
        """
        执行封装的函数。
        """
        return self.func(*args, **kwargs)

def search_tool_func(query: str):
    """
    搜索工具的具体实现函数。
    调用 search_web 执行搜索，并格式化结果。
    """
    results = search_web(query, count=5)
    if not results or "items" not in results:
        return "未找到搜索结果。"
    
    formatted = []
    for i, item in enumerate(results.get("items", []), 1):
        title = item.get("name", item.get("title", "No Title"))
        snippet = item.get("snippet", "No Snippet")
        link = item.get("url", item.get("link", "No Link"))
        formatted.append(f"Source {i}:\nTitle: {title}\nLink: {link}\nContent: {snippet}\n")
    
    return "\n".join(formatted)

# 初始化所有可用工具
search_tool = Tool(
    name="web_search",
    description="联网搜索信息。用于获取通用知识、新闻或验证静态事实。",
    func=search_tool_func
)

# 工具字典，供 Agent 查找和调用
AVAILABLE_TOOLS = {
    "web_search": search_tool
}
