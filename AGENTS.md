# Fast Anti Fraud — Agent Notes

## 项目结构

```
fast-anti-fraud/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── main.py          # FastAPI 入口
│   │   ├── schemas.py       # Pydantic 模型
│   │   ├── db.py            # SQLite schema + 连接
│   │   ├── config.py        # 读取 .env 配置
│   │   └── layer{1..5}/     # 五层反欺诈模块
│   ├── scripts/             # 训练/工具脚本
│   ├── config/              # JSON 配置（规则等）
│   ├── models/              # 序列化模型（gitignored）
│   └── tests/               # pytest 测试
├── frontend/                # React + Vite + Tailwind（待建）
├── data/                    # 数据集（gitignored）
├── docs/                    # 设计文档
├── .env                     # 环境变量（gitignored）
└── .venv/                   # Python 虚拟环境
```

## 开发约定

- Python 3.12，使用 `backend/requirements.txt`
- 后端使用 FastAPI + Pydantic + SQLite + LightGBM + NetworkX
- 所有后端业务逻辑必须有 pytest 覆盖（TDD）
- 函数长度 ≤ 50 行，参数 ≤ 5 个，嵌套 ≤ 3 层
- 配置统一通过 `app.config.get()` / `get_required()` 读取 `.env`
- 模型文件（`*.pkl`, `*.zip`, SQLite `.db`）不提交 git

## 环境变量

复制 `.env.example` 为 `.env` 并填写：

```bash
KIMI_API_KEY=sk-your-key-here
SQLITE_PATH=./data/faf.db
API_PORT=8081
MODEL_PATH=./backend/models
RULES_PATH=./backend/config/rules.json
```

## 常用命令

```bash
# 测试
cd backend && ../.venv/Scripts/python.exe -m pytest tests/ -v

# 启动后端（注意端口 8080 可能被占用，默认改用 8081）
cd backend && ../.venv/Scripts/uvicorn.exe app.main:app --reload --port 8081

# 重新训练 Layer 1 模型
cd backend && ../.venv/Scripts/python.exe scripts/train_l1.py --data ../data/creditcard/creditcard.csv --out models
```

## 注意事项

- `D:\Program Files\Python312` 缺少 pip/venv，当前 `.venv` 由系统 Python 创建
- Kaggle CLI 2.x 使用 `~/.kaggle/access_token` 而非旧版 `kaggle.json`
- POC 阶段 Layer 1 模型仅使用 `Amount` 特征简化演示
- Kimi API base URL 为 `https://api.moonshot.cn/v1`
