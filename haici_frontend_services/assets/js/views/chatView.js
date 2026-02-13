/**
 * 聊天页面核心逻辑 - Markdown渲染+文档展示+渲染切换
 */
const ChatView = {
    els: {
        chatContent: null,
        emptyTip: null,
        msgInput: null,
        sendBtn: null,
        themeSwitch: null,
        body: document.body,
        userIdInput: null,
        sessionIdInput: null,
        resetIdBtn: null,
        messageContainer: null,
        characterUser: null,
        characterAi: null,
        documentPanel: null,
        docTitle: null,
        docContent: null,
        docToggleBtn: null,
        docToggleIcon: null
    },

    // 角色主题配置
    characterThemes: {
        user: [
            { bg: "linear-gradient(135deg, #3b82f6, #2563eb)", name: "用户", desc: "人类对话者" },
            { bg: "linear-gradient(135deg, #ec4899, #db2777)", name: "冒险家", desc: "探索未知的旅人" },
            { bg: "linear-gradient(135deg, #f59e0b, #d97706)", name: "战士", desc: "勇往直前的勇者" }
        ],
        ai: [
            { bg: "linear-gradient(135deg, #10b981, #059669)", name: "算法助手", desc: "智能对话AI" },
            { bg: "linear-gradient(135deg, #8b5cf6, #7c3aed)", name: "魔法师", desc: "掌握数据的法师" },
            { bg: "linear-gradient(135deg, #ef4444, #dc2626)", name: "守护者", desc: "守护答案的卫士" }
        ]
    },
    currentThemeIndex: { user: 0, ai: 0 },
    // 渲染状态缓存
    renderState: new Map(), // key: messageId, value: true(渲染)/false(原始)

    /**
     * 初始化页面
     */
    init() {
        // 初始化DOM元素引用（必须和HTML里的ID/类名对应）
        this.els = {
            // 文档内容容器（对应HTML里的id="doc-content"）
            docContent: document.getElementById('doc-content'),
            // 文档标题（对应HTML里的id="doc-title"）
            docTitle: document.getElementById('doc-title'),
            // 文档面板整体（对应HTML里的id="document-panel"）
            documentPanel: document.getElementById('document-panel'),
            // 折叠/展开按钮的图标（对应HTML里的id="doc-toggle-icon"）
            docToggleIcon: document.getElementById('doc-toggle-icon'),
            // 折叠/展开按钮本身（对应HTML里的id="doc-toggle-btn"）
            docToggleBtn: document.getElementById('doc-toggle-btn')
        };
        this.initElements();
        StateManager.init();
        this.initTheme();
        this.initIdManager();
        this.bindEvents();
        this.addWelcomeMessage();
        this.initCharacterInteraction();
        this.initDocumentPanel(); // 初始化文档面板
        setTimeout(() => {
            this.els.msgInput.focus();
            this.autoScrollToBottom();
        }, 500);

    },

    /**
     * 初始化DOM元素
     */
    initElements() {
        // 基础元素
        this.els.chatContent = DomUtils.getEl("chatContent");
        this.els.emptyTip = DomUtils.getEl("emptyTip");
        this.els.msgInput = DomUtils.getEl("msgInput");
        this.els.sendBtn = DomUtils.getEl("sendBtn");
        this.els.themeSwitch = DomUtils.getEl("themeSwitch");
        // ID元素
        this.els.userIdInput = DomUtils.getEl("userIdInput");
        this.els.sessionIdInput = DomUtils.getEl("sessionIdInput");
        this.els.resetIdBtn = DomUtils.getEl("resetIdBtn");
        // 核心元素
        this.els.messageContainer = DomUtils.getEl("messageContainer");
        this.els.characterUser = DomUtils.getEl("characterUser");
        this.els.characterAi = DomUtils.getEl("characterAi");
        // 文档面板元素
        this.els.documentPanel = DomUtils.getEl("documentPanel");
        this.els.docTitle = DomUtils.getEl("docTitle");
        this.els.docContent = DomUtils.getEl("docContent");
        this.els.docToggleBtn = DomUtils.getEl("docToggleBtn");
        this.els.docToggleIcon = DomUtils.getEl("docToggleIcon");
    },

    /**
     * 初始化主题
     */
    initTheme() {
        const { isDarkMode } = StateManager.getState();
        if (isDarkMode) {
            this.els.body.classList.add("dark-mode");
            this.els.themeSwitch.classList.add("active");
            // 适配代码高亮深色模式
            document.querySelectorAll("pre code").forEach(block => {
                hljs.highlightElement(block);
            });
        }
    },

    /**
     * 初始化ID展示
     */
    initIdManager() {
        const { userId, sessionId } = StateManager.getState();
        this.els.userIdInput.value = userId;
        this.els.sessionIdInput.value = sessionId;
    },

    /**
     * 初始化角色交互
     */
    initCharacterInteraction() {
        // 用户角色切换
        DomUtils.on(this.els.characterUser, "click", () => {
            this.currentThemeIndex.user = (this.currentThemeIndex.user + 1) % this.characterThemes.user.length;
            const theme = this.characterThemes.user[this.currentThemeIndex.user];
            this.els.characterUser.style.background = theme.bg;
            this.els.characterUser.querySelector(".character-name").textContent = theme.name;
            this.els.characterUser.querySelector(".character-desc").textContent = theme.desc;
            
            this.els.characterUser.classList.add("active");
            this.els.characterAi.classList.remove("active");
            setTimeout(() => {
                this.els.characterUser.classList.remove("active");
            }, 600);
        });

        // AI角色切换
        DomUtils.on(this.els.characterAi, "click", () => {
            this.currentThemeIndex.ai = (this.currentThemeIndex.ai + 1) % this.characterThemes.ai.length;
            const theme = this.characterThemes.ai[this.currentThemeIndex.ai];
            this.els.characterAi.style.background = theme.bg;
            this.els.characterAi.querySelector(".character-name").textContent = theme.name;
            this.els.characterAi.querySelector(".character-desc").textContent = theme.desc;
            
            this.els.characterAi.classList.add("active");
            this.els.characterUser.classList.remove("active");
            setTimeout(() => {
                this.els.characterAi.classList.remove("active");
            }, 600);
        });

        // 初始选中AI角色
        this.els.characterAi.classList.add("active");
        setTimeout(() => {
            this.els.characterAi.classList.remove("active");
        }, 1000);
    },

    /**
     * 初始化文档面板
     */
    initDocumentPanel() {
        // 折叠/展开切换
        DomUtils.on(this.els.docToggleBtn, "click", () => {
            this.els.documentPanel.classList.toggle("collapsed");
            if (this.els.documentPanel.classList.contains("collapsed")) {
                this.els.docToggleIcon.innerHTML = '<use xlink:href="#icon-expand"/>';
                this.els.docToggleBtn.setAttribute("title", "展开文档面板");
            } else {
                this.els.docToggleIcon.innerHTML = '<use xlink:href="#icon-collapse"/>';
                this.els.docToggleBtn.setAttribute("title", "折叠文档面板");
            }
            // 重新渲染消息（适配宽度变化）
            this.renderMessages();
        });
    },

    /**
     * 绑定事件
     */
    bindEvents() {
        // 发送按钮
        DomUtils.on(this.els.sendBtn, "click", this.handleSendMessage.bind(this));
        // 回车发送
        DomUtils.on(this.els.msgInput, "keydown", (e) => {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                this.handleSendMessage();
            }
        });
        // 输入框变化
        DomUtils.on(this.els.msgInput, "input", this.handleInputChange.bind(this));
        // 主题切换
        DomUtils.on(this.els.themeSwitch, "click", this.toggleTheme.bind(this));
        // 重置ID
        DomUtils.on(this.els.resetIdBtn, "click", this.resetIds.bind(this));
        // ID输入框失焦保存
        DomUtils.on(this.els.userIdInput, "blur", this.saveIds.bind(this));
        DomUtils.on(this.els.sessionIdInput, "blur", this.saveIds.bind(this));
    },

    /**
     * 重置随机ID
     */
    resetIds() {
        const newUserId = IdUtils.generateRandomId();
        const newSessionId = IdUtils.generateRandomId();
        this.els.userIdInput.value = newUserId;
        this.els.sessionIdInput.value = newSessionId;
        StateManager.updateIds(newUserId, newSessionId);
        this.els.resetIdBtn.style.transform = "translateY(2px)";
        setTimeout(() => this.els.resetIdBtn.style.transform = "translateY(-1px)", 100);
        alert("ID已重置为随机值！");
    },

    /**
     * 保存ID
     */
    saveIds() {
        const userId = this.els.userIdInput.value.trim();
        const sessionId = this.els.sessionIdInput.value.trim();
        if (!userId || !sessionId) {
            alert("User ID和Session ID不能为空！");
            const { userId: oldUserId, sessionId: oldSessionId } = StateManager.getState();
            this.els.userIdInput.value = oldUserId;
            this.els.sessionIdInput.value = oldSessionId;
            return;
        }
        StateManager.updateIds(userId, sessionId);
    },

    /**
     * 处理输入框变化
     */
    handleInputChange() {
        const value = this.els.msgInput.value.trim();
        const { isSending } = StateManager.getState();
        this.els.sendBtn.disabled = !value || isSending;
    },

    /**
     * 切换主题
     */
    toggleTheme() {
        const { isDarkMode } = StateManager.getState();
        const newMode = !isDarkMode;
        StateManager.update({ isDarkMode: newMode });
        this.els.body.classList.toggle("dark-mode", newMode);
        this.els.themeSwitch.classList.toggle("active", newMode);
        this.els.themeSwitch.style.transform = "scale(1.1)";
        setTimeout(() => this.els.themeSwitch.style.transform = "scale(1)", 200);
        
        // 重新高亮代码（适配深色模式）
        document.querySelectorAll("pre code").forEach(block => {
            hljs.highlightElement(block);
        });
    },

    /**
     * 添加欢迎消息
     */
    addWelcomeMessage() {
        const welcomeMsg = {
            sender: "AI",
            content: "你好！我是算法对话助手😊，有什么想对我说的？",
            time: DateFormat.formatFullTime(new Date()),
            id: `welcome_${Date.now()}`
        };
        // 默认渲染Markdown
        this.renderState.set(welcomeMsg.id, true);
        StateManager.addMessage(welcomeMsg);
        this.renderMessages();
    },

    /**
     * 自动滚动到底部
     */
    autoScrollToBottom() {
        this.els.chatContent.scrollTo({
            top: this.els.chatContent.scrollHeight,
            behavior: "smooth"
        });
        setTimeout(() => {
            this.els.chatContent.scrollTop = this.els.chatContent.scrollHeight;
        }, 100);
    },

    /**
     * 更新AI中间消息
     */
    updateAiMiddleMessage(placeholderId, content) {
        StateManager.updateMessageContent(placeholderId, content, true);
        this.renderMessages();
        this.autoScrollToBottom();
    },

    /**
     * 渲染Markdown内容
     */
    // chatView.js 中补充/修正 renderMarkdown 方法
    renderMarkdown(content) {
            if (!content) return "";
            return marked.parse(content, {
              highlight: function(code, lang) {
                if (lang && hljs.getLanguage(lang)) {
                  return hljs.highlight(code, { language: lang }).value;
                }
                return hljs.highlightAuto(code).value;
              }
            });
        }, // 必须加逗号分隔对象方法

        /**
         * 切换消息渲染状态（渲染/原始）
         */

        toggleMessageRender(messageId, contentEl, originalContent) {
            const currentState = this.renderState.get(messageId) || true;
        const newState = !currentState;

        if (newState) {
          contentEl.innerHTML = this.renderMarkdown(originalContent);
          contentEl.classList.add("markdown");
        } else {
          contentEl.textContent = originalContent;
          contentEl.classList.remove("markdown");
        }

        this.renderState.set(messageId, newState);
        // 修复：hljs.highlightElement 是浏览器版正确方法（不是highlightBlock）
        document.querySelectorAll("pre code").forEach(block => {
          hljs.highlightElement(block);
        });
      },

    /**
    * 展示文档内容
    */
    showDocument(documentContent, title = "参考文档") {
        // 核心容错1：初始化els对象，防止this.els为undefined
        if (!this.els) {
            console.warn('showDocument: this.els 未初始化，跳过文档渲染');
            return;
        }
        // 核心容错2：检查docContent和docTitle是否存在（这是报错的关键）
        if (!this.els.docContent || !this.els.docTitle) {
            console.warn('showDocument: 未找到docContent/docTitle元素，请检查this.els初始化');
            return;
        }

        // 1. 处理空内容
        if (!documentContent || documentContent.trim() === "") {
            this.els.docContent.innerHTML = `
                <div class="doc-empty">
                    <svg><use xlink:href="#icon-document"/></svg>
                    <p>暂无相关文档<br/>发送消息后可能会展示参考文档</p>
                </div>
            `;
            this.els.docTitle.textContent = "参考文档";
            return;
        }

        // 2. 渲染文档（修复变量名+逻辑）
        this.els.docTitle.textContent = title;
        // 渲染Markdown（加try/catch防止marked报错）
        try {
            this.els.docContent.innerHTML = this.renderMarkdown(documentContent);
        } catch (err) {
            console.error('渲染Markdown失败：', err);
            this.els.docContent.textContent = documentContent; // 降级显示纯文本
        }

        // 3. 代码高亮（加容错，避免hljs未定义）
        if (window.hljs && typeof hljs.highlightElement === 'function') {
            this.els.docContent.querySelectorAll("pre code").forEach(block => {
                hljs.highlightElement(block);
            });
        } else {
            console.warn('hljs未加载，跳过代码高亮');
        }

        // 4. 展开文档面板（加容错）
        if (this.els.documentPanel && this.els.docToggleIcon && this.els.docToggleBtn) {
            if (this.els.documentPanel.classList.contains("collapsed")) {
                this.els.documentPanel.classList.remove("collapsed");
                this.els.docToggleIcon.innerHTML = '<use xlink:href="#icon-collapse"/>';
                this.els.docToggleBtn.setAttribute("title", "折叠文档面板");
            }
        }
    },

    /**
     * 处理发送消息（核心：Markdown+文档展示）
     */
    handleSendMessage: preventRepeat(async function() {
        const userMsg = this.els.msgInput.value.trim();
        const { isSending, messageList } = StateManager.getState();
        
        if (!userMsg || isSending) return;

        // 1. 保存ID
        this.saveIds();
        const userId = this.els.userIdInput.value.trim();
        const sessionId = this.els.sessionIdInput.value.trim();
        if (!userId || !sessionId) {
            alert("User ID和Session ID不能为空！");
            return;
        }

        // 2. 初始化状态
        StateManager.update({ isSending: true });
        this.els.sendBtn.disabled = true;
        this.els.msgInput.value = "";

        // 3. 添加用户消息
        const userMessage = {
            sender: "用户",
            content: userMsg,
            time: DateFormat.formatFullTime(new Date()),
            id: `user_${Date.now()}`
        };
        StateManager.addMessage(userMessage);
        this.renderMessages();
        this.autoScrollToBottom();

        // 4. 添加AI中间消息
        const aiPlaceholderId = `ai_placeholder_${Date.now()}`;
        const placeholderMsg = {
            id: aiPlaceholderId,
            sender: "AI",
            content: "🤔 正在处理你的请求...",
            time: DateFormat.formatFullTime(new Date()),
            isMiddle: true
        };
        StateManager.addMessage(placeholderMsg);
        this.renderMessages();
        this.autoScrollToBottom();

        // 5. 生成context
        const contextStr = ChatUtils.generateContextString(messageList);

        try {
            await ChatApi.sendStreamMessage(
                userMsg,
                sessionId,
                userId,
                contextStr,
                // 流式中间过程
                (chunk) => {
                    if (chunk.code === 102 && chunk.data) {
                        let middleContent = "";
                        if (typeof chunk.data === "string") {
                            middleContent = chunk.data;
                        } else if (chunk.data.explanation) {
                            middleContent = chunk.data.explanation;
                        } else if (chunk.data.function_calls) {
                            middleContent = `正在执行函数：${chunk.data.function_calls[0]?.name || "处理数据"}`;
                        } else if (chunk.data.next_stage) {
                            middleContent = `正在${chunk.data.next_stage}...`;
                        } else {
                            middleContent = "正在分析你的请求，请稍候...";
                        }
                        this.updateAiMiddleMessage(aiPlaceholderId, middleContent);
                    }
                },
                // 最终结果（检测文档flag）
                (finalData) => {
                    const finalContent = finalData.data.final_result || "抱歉，我没有理解你的意思。";
                    // 更新AI消息
                    StateManager.updateMessageContent(aiPlaceholderId, finalContent, false);
                    // 缓存渲染状态（默认渲染）
                    this.renderState.set(aiPlaceholderId, true);
                    
                    // 检测并展示文档
                    if (finalData.data.reply_document_flag === true && finalData.data.document) {
                        this.showDocument(finalData.data.document, "参考文档");
                    } else {
                        this.showDocument(""); // 清空文档
                    }
                    
                    StateManager.update({ isSending: false });
                    this.renderMessages();
                    this.autoScrollToBottom();
                    this.els.msgInput.focus();
                },
                // 错误处理
                (error) => {
                    const errorContent = `❌ 出错了：${error.msg || "未知错误"}`;
                    StateManager.updateMessageContent(aiPlaceholderId, errorContent, false);
                    this.showDocument(""); // 清空文档
                    StateManager.update({ isSending: false });
                    this.renderMessages();
                    this.autoScrollToBottom();
                    this.els.msgInput.focus();
                }
            );
        } catch (error) {
            console.error("发送消息失败：", error);
            const errorContent = "🌐 网络错误，无法连接到规划器后端！";
            StateManager.updateMessageContent(aiPlaceholderId, errorContent, false);
            this.showDocument(""); // 清空文档
            StateManager.update({ isSending: false });
            this.renderMessages();
            this.autoScrollToBottom();
            this.els.msgInput.focus();
        }
    }, AppConfig.DEBOUNCE_TIME),

    /**
     * 渲染消息列表（Markdown适配）
     */
    renderMessages() {
        const { messageList } = StateManager.getState();
        
        DomUtils.setStyle(this.els.emptyTip, {
            display: messageList.length > 0 ? "none" : "flex"
        });

        this.els.messageContainer.innerHTML = "";
        if (messageList.length === 0) {
            this.els.messageContainer.appendChild(this.els.emptyTip);
            return;
        }

        const groupedMessages = this.groupMessagesByHour(messageList);

        groupedMessages.forEach(group => {
            const timeGroup = DomUtils.createEl("div", { className: "time-group" });
            timeGroup.innerHTML = `<span>${group.time}</span>`;
            this.els.messageContainer.appendChild(timeGroup);

            group.messages.forEach(msg => {
                const messageEl = this.createMessageElement(msg);
                this.els.messageContainer.appendChild(messageEl);
            });
        });

        this.autoScrollToBottom();
    },

    /**
     * 按小时分组消息
     */
    groupMessagesByHour(messages) {
        if (!messages.length) return [];

        const groups = [];
        let currentGroup = { time: "", messages: [] };

        messages.forEach(msg => {
            const msgTime = new Date(msg.time);
            const groupTime = DateFormat.formatGroupTime(msgTime);

            if (currentGroup.time !== groupTime) {
                if (currentGroup.messages.length) groups.push(currentGroup);
                currentGroup = { time: groupTime, messages: [msg] };
            } else {
                currentGroup.messages.push(msg);
            }
        });

        if (currentGroup.messages.length) groups.push(currentGroup);
        return groups;
    },

    /**
     * 创建消息元素（Markdown+切换按钮）
     */
    createMessageElement(msg) {
        const messageDiv = DomUtils.createEl("div", {
            className: `message ${msg.sender === "用户" ? "user-message" : "ai-message"}`
        });

        // 头像
        const avatarText = msg.sender === "用户" ? "用" : "AI";
        const avatar = DomUtils.createEl("div", { className: "avatar" }, avatarText);
        
        // 消息包装器
        const wrapper = DomUtils.createEl("div", { className: "message-wrapper" });
        
        // 消息内容
        const contentClass = msg.isMiddle 
            ? "message-content middle middle-loading" 
            : "message-content";
        const contentEl = DomUtils.createEl("div", { className: contentClass });
        
        // AI消息添加Markdown渲染和切换按钮
        if (msg.sender === "AI" && !msg.isMiddle) {
            const messageId = msg.id || `ai_${Date.now()}`;
            const renderState = this.renderState.get(messageId) || true;
            
            // 设置初始内容
            if (renderState) {
                contentEl.innerHTML = this.renderMarkdown(msg.content);
                contentEl.classList.add("markdown");
            } else {
                contentEl.textContent = msg.content;
            }
            
            // 添加渲染切换按钮
//            const toggleBtn = DomUtils.createEl("button", {
//                className: "render-toggle-btn",
//                title: renderState ? "查看原始文本" : "查看渲染效果"
//            }, renderState ? "源" : "渲");
//
//            // 绑定切换事件
//            DomUtils.on(toggleBtn, "click", () => {
//                this.toggleMessageRender(messageId, contentEl, msg.content);
//                // 更新按钮文本和提示
//                const newState = this.renderState.get(messageId);
//                toggleBtn.textContent = newState ? "源" : "渲";
//                toggleBtn.setAttribute("title", newState ? "查看原始文本" : "查看渲染效果");
//            });
//
//            contentEl.appendChild(toggleBtn);
        } else {
            // 用户消息/中间消息直接显示文本
            contentEl.textContent = msg.content || "🤖 正在生成回复...";
        }
        
        // 消息时间
        const time = DomUtils.createEl("div", { className: "message-time" }, DateFormat.formatMessageTime(new Date(msg.time)));

        // 组装
        wrapper.appendChild(contentEl);
        wrapper.appendChild(time);
        messageDiv.appendChild(avatar);
        messageDiv.appendChild(wrapper);

        // 代码高亮
        setTimeout(() => {
            document.querySelectorAll("pre code").forEach(block => {
                hljs.highlightElement(block);
            });
        }, 0);

        return messageDiv;
    },
};

// 页面加载完成后初始化
window.addEventListener("DOMContentLoaded", () => {
    ChatView.init();
});


// 补充StateManager方法
if (!StateManager.updateMessageContent) {
    StateManager.updateMessageContent = function(messageId, content, isMiddle) {
        const messageList = this.getState().messageList;
        const msgIndex = messageList.findIndex(msg => msg.id === messageId);
        if (msgIndex !== -1) {
            messageList[msgIndex].content = content;
            messageList[msgIndex].isMiddle = isMiddle;
            this.update({ messageList });
        }
    };
}