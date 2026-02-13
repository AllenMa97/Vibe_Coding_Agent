/**
 * 流式聊天接口封装 - 适配ID传递
 */
const ChatApi = {
    /**
     * 流式发送消息到规划器接口
     * @param {string} userInput 用户输入
     * @param {string} sessionId 会话ID
     * @param {string} userId 用户ID
     * @param {string} context 对话上下文JSON字符串
     * @param {Function} onChunk 流式回调：每收到一个chunk就调用 (chunkData) => {}
     * @param {Function} onComplete 完成回调：最后一个chunk（code:200）时调用 (finalData) => {}
     * @param {Function} onError 错误回调
     */
    async sendStreamMessage(
        userInput,
        sessionId = "",
        userId = "",
        context = "[]",
        onChunk = () => {},
        onComplete = () => {},
        onError = () => {}
    ) {
        const url = `${AppConfig.API_BASE_URL}${AppConfig.CHAT_API_PATH}`;
        const requestBody = {
            session_id: sessionId,       // 使用当前会话ID
            user_id: userId,             // 使用当前用户ID
            lang: "zh-CN",
            data: null,
            stream_flag: true,           // 开启流式返回
            user_input: userInput,
            context: context
        };

        try {
            const response = await fetch(url, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                const errorData = await response.json();
                onError(errorData);
                return;
            }

            // 流式读取响应体
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                // 把二进制转成字符串，拼到缓冲区
                buffer += decoder.decode(value, { stream: true });

                // 按换行符分割，逐行处理 SSE 格式
                const lines = buffer.split("\n");
                buffer = lines.pop(); // 最后一行可能不完整，留到下次

                for (const line of lines) {
                    if (!line.trim()) continue; // 跳过空行
                    if (line.startsWith("data: ")) {
                        const jsonStr = line.slice(6).trim(); // 去掉 "data: " 前缀
                        try {
                            const chunk = JSON.parse(jsonStr);
                            onChunk(chunk); // 回调中间过程

                            // 如果是最终结果（code:200），触发完成回调
                            if (chunk.code === 200) {
                                onComplete(chunk);
                            }
                        } catch (e) {
                            console.warn("解析流式chunk失败：", e, "原始行：", line);
                        }
                    }
                }
            }
        } catch (error) {
            console.error("流式请求失败：", error);
            onError(error);
        }
    }
};