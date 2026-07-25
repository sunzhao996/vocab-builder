# 词根词缀背单词

通过词源理解单词，记得更牢。

## 技术栈

- 后端：FastAPI + SQLite + SQLAlchemy
- 前端：Vue 3 + Vue Router + Pinia + Axios
- 大模型：DeepSeek API（词根词缀生成）

## 快速启动

### 1. 启动后端

```powershell
cd backend
$env:DEEPSEEK_API_KEY = "你的API密钥"
python main.py
```

后端运行在 http://localhost:8000

### 2. 启动前端

```powershell
cd frontend
npm install
npm run dev
```

前端运行在 http://localhost:5173

## 项目结构

```
vocab-builder/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── database.py          # SQLite 连接
│   ├── models.py            # 数据表模型
│   ├── schemas.py           # 数据验证模型
│   ├── routers/             # API 路由
│   │   ├── books.py         # 单词书管理
│   │   ├── words.py         # 单词查询
│   │   └── study.py         # 学习进度
│   ├── services/
│   │   └── deepseek.py      # DeepSeek API 封装
│   ├── data/                # 词汇数据
│   ├── scripts/             # 导入脚本
│   └── vocab.db             # 数据库文件
├── frontend/
│   ├── src/
│   │   ├── views/           # 6个页面
│   │   ├── router/          # 路由配置
│   │   ├── stores/          # 状态管理
│   │   └── api/             # API 封装
│   └── index.html
└── README.md
```

## 功能

- 单词书管理：新建/导入/删除单词书
- 三种背诵模式：顺序/随机/复习
- 单词释义页：词根拆解 + 词源故事 + 同源词
- 复习本：自动记录不会的单词
- 进度追踪：掌握度数据可视化
- 搜索：快速查找单词