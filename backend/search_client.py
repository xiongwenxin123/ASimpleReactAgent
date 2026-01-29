import requests
import json
from config import Config

def search_web(query: str, freshness: str = None, summary: bool = True, count: int = 10) -> dict:
    """
    使用 PPIO API 执行网络搜索。
    
    参数:
        query (str): 搜索查询词。
        freshness (str, optional): 新鲜度过滤器 (例如 "OneDay", "OneWeek", "OneMonth")。默认为 None。
        summary (bool, optional): 是否包含摘要。默认为 True。
        count (int, optional): 返回结果的数量。默认为 10。
        
    返回:
        dict: 搜索 API 的 JSON 响应。
    """
    url = Config.PPIO_SEARCH_URL
    
    # 构建请求体
    payload = {
        "query": query,
        "summary": summary,
        "count": count
    }
    
    # 如果指定了新鲜度，添加到请求体中
    if freshness:
        payload["freshness"] = freshness
        
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {Config.PPIO_API_KEY}"
    }
    
    try:
        # 发送 POST 请求
        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status() # 检查 HTTP 错误
        data = response.json()
        
        # 解析 PPIO/Bocha 的返回结构
        # 结构通常是 data -> webPages -> value -> [items]
        if "data" in data and "webPages" in data["data"] and "value" in data["data"]["webPages"]:
            return {"items": data["data"]["webPages"]["value"]}
        
        return data # 如果结构不同，返回原始数据
    except requests.exceptions.RequestException as e:
        print(f"网络搜索出错: {e}")
        if 'response' in locals() and response is not None:
             print(f"响应内容: {response.text}")
        return {}

if __name__ == "__main__":
    # 测试搜索功能
    results = search_web("Latest AI news", count=3)
    print(json.dumps(results, indent=2, ensure_ascii=False))
