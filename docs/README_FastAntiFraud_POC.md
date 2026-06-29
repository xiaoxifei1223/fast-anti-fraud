# Fast Anti Fraud — POC 开发指南

> **目标**: 单机快速验证五层反欺诈架构  
> **LLM**: Kimi API (Moonshot AI)  
> **规模**: 单机 Docker 即可运行

---

## 1. 必须下载的数据集

```bash
# 安装 Kaggle CLI
pip install kaggle

# 配置 Kaggle API Key
# 访问 https://www.kaggle.com/settings/account -> Create New API Token
mkdir -p ~/.kaggle && mv ~/Downloads/kaggle.json ~/.kaggle/

# 下载核心数据集（3个）
kaggle competitions download -c ieee-fraud-detection
kaggle datasets download -d mlg-ulb/creditcardfraud
kaggle datasets download -d ealaxi/paysim1

# 解压到项目目录
mkdir -p data/{ieee-cis,creditcard,paysim}
unzip -q ieee-fraud-detection.zip -d data/ieee-cis/
unzip -q creditcardfraud.zip -d data/creditcard/
unzip -q paysim1.zip -d data/paysim/
```

| 数据集 | 用途 | 路径 |
|--------|------|------|
| IEEE-CIS Fraud Detection | Layer 1 LightGBM 训练 | `data/ieee-cis/` |
| Credit Card Fraud | 快速原型/阈值调参 | `data/creditcard/` |
| PaySim | Layer 3 图构建/团伙检测 | `data/paysim/` |

---

## 2. 环境准备

### 2.1 系统依赖

```bash
# Ubuntu/macOS
python3 --version  # >= 3.11
node --version     # >= 18
```

### 2.2 Python 环境

```bash
mkdir fast-anti-fraud && cd fast-anti-fraud
python3 -m venv .venv
source .venv/bin/activate

pip install fastapi uvicorn lightgbm scikit-learn pandas numpy networkx openai sqlite3
```

### 2.3 前端环境

```bash
cd frontend
npm install -g pnpm
pnpm create vite@latest . --template react-ts
pnpm install zustand react-router-dom echarts axios tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

### 2.4 环境变量

创建 `.env`:

```bash
KIMI_API_KEY=sk-your-key-here
SQLITE_PATH=./data/faf.db
API_PORT=8080
```

---

## 3. 项目结构

```
fast-anti-fraud/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI 入口
│   │   ├── layer1/
│   │   │   └── detector.py      # LightGBM + 规则
│   │   ├── layer2/
│   │   │   └── reasoner.py      # Kimi API 调用
│   │   ├── layer3/
│   │   │   └── reviewer.py      # SQLite + NetworkX 复盘
│   │   ├── layer4/
│   │   │   └── redteam.py       # Kimi 红队模拟
│   │   ├── layer5/
│   │   │   └── evolution.py     # 规则调参
│   │   └── db.py                # SQLite 连接
│   ├── models/                  # 预训练模型
│   ├── data/                    # 数据集
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── TxnDetail.tsx
│   │   │   ├── Review.tsx
│   │   │   └── RedTeam.tsx
│   │   ├── components/
│   │   ├── stores/
│   │   └── App.tsx
│   └── package.json
├── data/                        # 数据集（gitignore）
└── README.md
```

---

## 4. 快速启动

### 4.1 启动后端

```bash
cd backend
uvicorn app.main:app --reload --port 8080
```

验证: `curl http://localhost:8080/health` → `{"status":"ok"}`

### 4.2 启动前端

```bash
cd frontend
pnpm dev
```

访问: `http://localhost:5173`

---

## 5. 核心接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/detect` | 提交交易，返回五层决策结果 |
| POST | `/review/run` | 手动触发 Layer 3 复盘 |
| POST | `/redteam/run` | 手动触发 Layer 4 红队测试 |
| GET | `/health` | 健康检查 |

---

## 6. 开发顺序（建议）

1. **Day 1**: 数据下载 + Layer 1（LightGBM 训练 + 规则）
2. **Day 2**: Layer 2（Kimi API 接入 + JSON 输出）
3. **Day 3**: Layer 3（SQLite 复盘 + NetworkX 团伙检测）
4. **Day 4**: 前端监控台 + 交易详情页
5. **Day 5**: Layer 4（红队剧本 + Kimi 模拟）+ Layer 5（规则调参）
6. **Day 6**: 复盘页 + 红队页 + 端到端联调

---

## 7. 参考文档

| 文档 | 说明 |
|------|------|
| `spec.md` | 后端模块详细设计 |
| `frontend.md` | 前端页面与组件设计 |

---

*POC 阶段，快速验证，不追求完备。*
