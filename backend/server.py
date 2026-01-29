from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import asyncio
from agent import ReActAgent
import json

app = FastAPI()

# 挂载静态文件目录，用于服务前端文件
# 前端文件在 ../frontend 目录下
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

@app.get("/")
async def get():
    """
    返回前端主页。
    在实际部署中，通常由 Nginx 服务静态文件，这里为了开发方便直接返回 HTML。
    """
    with open("../frontend/index.html", "r", encoding="utf-8") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket 端点，处理实时对话。
    """
    await websocket.accept()
    
    # 为每个连接实例化一个新的 Agent，或者在这里管理 Session
    # 注意：ReActAgent 目前是同步的，为了不阻塞 WebSocket 循环，
    # 我们需要将其运行在线程池中，或者修改 Agent 为异步。
    # 这里简单起见，使用 run_in_executor 运行同步的 agent.run
    
    # 实例化 Agent (支持多轮对话)
    agent = ReActAgent()
    
    try:
        while True:
            # 接收用户消息
            data = await websocket.receive_text()
            print(f"Received message: {data}")
            
            # 发送 "正在思考..." 的状态（可选）
            # await websocket.send_text(json.dumps({"type": "status", "content": "Thinking..."}))
            
            # 在线程池中运行 Agent 的同步 run 方法
            loop = asyncio.get_event_loop()
            answer = await loop.run_in_executor(None, agent.run, data)
            
            # 发送回复
            response_data = json.dumps({
                "type": "message",
                "role": "assistant",
                "content": answer
            })
            await websocket.send_text(response_data)
            
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"Error: {e}")
        await websocket.close()

if __name__ == "__main__":
    # 启动服务器
    uvicorn.run("server:app", host="127.0.0.1", port=12346, reload=False)
