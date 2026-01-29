document.addEventListener('DOMContentLoaded', () => {
    const messagesContainer = document.getElementById('chat-messages');
    const messageInput = document.getElementById('message-input');
    const sendBtn = document.getElementById('send-btn');

    // 建立 WebSocket 连接
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;
    const socket = new WebSocket(wsUrl);

    socket.onopen = () => {
        console.log('Connected to server');
    };

    socket.onmessage = (event) => {
        const data = JSON.parse(event.data);
        if (data.type === 'message') {
            appendMessage('assistant', data.content);
            // 移除可能的 "typing" 指示器
            removeTypingIndicator();
        }
    };

    socket.onclose = () => {
        console.log('Disconnected from server');
        appendMessage('system', '连接已断开，请刷新页面重试。');
    };

    socket.onerror = (error) => {
        console.error('WebSocket Error:', error);
    };

    // 发送消息
    function sendMessage() {
        const text = messageInput.value.trim();
        if (text && socket.readyState === WebSocket.OPEN) {
            // 显示用户消息
            appendMessage('user', text);
            
            // 发送给服务器
            socket.send(text);
            
            // 清空输入框
            messageInput.value = '';
            
            // 显示 "对方正在输入..."
            showTypingIndicator();
        }
    }

    // 绑定事件
    sendBtn.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // 添加消息到界面
    function appendMessage(role, text) {
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message');
        messageDiv.classList.add(role);

        const bubble = document.createElement('div');
        bubble.classList.add('bubble');
        
        // 简单处理换行
        bubble.innerHTML = text.replace(/\n/g, '<br>');

        messageDiv.appendChild(bubble);
        messagesContainer.appendChild(messageDiv);
        
        // 滚动到底部
        scrollToBottom();
    }

    // 滚动到底部
    function scrollToBottom() {
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
    }

    // 显示正在输入指示器
    let typingIndicator = null;
    function showTypingIndicator() {
        if (typingIndicator) return;
        
        typingIndicator = document.createElement('div');
        typingIndicator.classList.add('message', 'assistant');
        typingIndicator.innerHTML = '<div class="bubble" style="color: #888; font-style: italic;">正在思考...</div>';
        messagesContainer.appendChild(typingIndicator);
        scrollToBottom();
    }

    function removeTypingIndicator() {
        if (typingIndicator) {
            typingIndicator.remove();
            typingIndicator = null;
        }
    }
});