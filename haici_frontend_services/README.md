# 项目架构
```
    haici_frontend_services/          # 根目录
    ├── assets/                       # 静态资源
    │   ├── css/                      # 样式文件
    │   │   ├── base.css              # 基础样式（重置/通用样式）
    │   │   ├── chat.css              # 聊天页面样式
    │   │   └── theme.css             # 主题相关样式
    │   ├── icons/                    # 图标资源（可选）
    │   └── js/                       # 脚本文件
    │       ├── api/                  # 接口请求模块
    │       │   └── chatApi.js        # 聊天接口封装
    │       ├── config/               # 配置模块
    │       │   └── appConfig.js      # 全局配置
    │       ├── core/                 # 核心逻辑
    │       │   ├── eventBus.js       # 简易事件总线（可选）
    │       │   └── stateManager.js   # 状态管理
    │       ├── utils/                # 工具函数
    │       │   ├── dateFormat.js     # 时间格式化
    │       │   ├── domUtils.js       # DOM操作工具
    │       │   └── debounce.js       # 防抖工具
    │       └── views/                # 页面逻辑
    │           └── chatView.js       # 聊天页面核心逻辑
    ├── index.html                    # 入口HTML
    └── favicon.ico                   # 网站图标（可选）
```

