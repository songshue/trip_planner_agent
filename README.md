# HelloAgents智能旅行助手

## 项目概述
智能旅行助手是一个基于AI的旅游规划平台，能够根据用户需求智能生成个性化的旅行计划，提供地图展示、兴趣点推荐和旅行攻略下载等功能。

## 技术栈

### 前端
- Vue 3 + TypeScript
- Vite
- Ant Design Vue
- Vue Router
- Axios
- 高德地图API
- html2canvas + jspdf (PDF导出)

### 后端
- Python 3.11
- FastAPI
- Uvicorn
- 高德地图API服务
- Unsplash图片服务

### AI技术
- **多智能体协作(Multi-Agent Collaboration)**：基于HelloAgents框架构建的专业智能体团队
- **MCP(Multi-Agent Collaboration Protocol)**：实现智能体间的高效协作通信
- **大语言模型(LLM)**：用于自然语言理解和生成智能旅行建议
- **工具调用(Tool Calling)**：智能体调用外部API获取实时数据
- **专业智能体分工**：
  - 景点搜索Agent：负责根据用户偏好搜索合适景点
  - 餐厅推荐Agent：根据位置推荐周边餐饮
  - 天气查询Agent：获取目的地实时天气信息
  - 酒店推荐Agent：推荐符合需求的住宿
  - 行程规划Agent：整合信息生成完整旅行计划
- **单例模式**：高效管理多智能体系统实例

## 功能特点

1. **智能旅行计划生成**
   - 基于**多智能体协作系统**，由多个专业智能体协同完成
   - 根据用户输入的目的地、时间、偏好等信息进行智能分析
   - 利用**大语言模型(LLM)** 生成个性化旅行路线
   - 自动推荐最佳景点和行程安排，考虑景点间距离和游览时间

2. **地图可视化**
   - 集成高德地图API，通过**工具调用**获取实时地图数据
   - 直观展示AI规划的旅行路线和景点位置
   - 提供地图交互功能，支持缩放、平移和信息查看

3. **兴趣点(POI)查询**
   - 由**景点搜索Agent**和**餐厅推荐Agent**专门负责
   - 支持各类景点、餐厅、酒店等智能查询
   - 提供详细的POI信息展示，包括地址、评分、价格等
   - 基于用户偏好进行智能筛选和排序

4. **旅行攻略导出**
   - 支持将AI生成的旅行计划导出为PDF格式
   - 包含完整的行程安排、地图和实用建议
   - 方便打印和离线查看，保留AI规划的所有细节

## 项目结构

```
tourism_planning/
├── background/              # 后端服务
│   ├── app/
│   │   ├── agents/         # AI代理模块 (核心)
│   │   │   └── trip_planner_agent.py  # 多智能体旅行规划系统
│   │   ├── api/            # API路由
│   │   │   └── routes/     # 具体路由实现
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 外部服务集成
│   │   │   ├── amap_service.py    # 高德地图服务
│   │   │   ├── llm_service.py     # 大语言模型服务
│   │   │   └── unsplash_service.py # 图片服务
│   │   └── config.py       # 配置文件
│   ├── .env                # 环境变量
│   └── run.py              # 启动脚本
├── frontend/               # 前端应用
│   ├── src/
│   │   ├── services/       # API服务
│   │   ├── types/          # TypeScript类型定义
│   │   ├── views/          # 页面组件
│   │   ├── App.vue         # 根组件
│   │   └── main.ts         # 入口文件
│   ├── .env                # 环境变量
│   ├── package.json        # 前端依赖
│   └── vite.config.ts      # Vite配置
└── README.md               # 项目说明文档
```

## 安装和运行

### 前端

1. 进入前端目录
```bash
cd frontend
```

2. 安装依赖
```bash
npm install
```

3. 启动开发服务器
```bash
npm run dev
```

4. 构建生产版本
```bash
npm run build
```

### 后端

1. 进入后端目录
```bash
cd background
```

2. 安装依赖
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
```

3. 启动开发服务器
```bash
python run.py
```

## 环境变量配置

### 前端 (.env)
```
VITE_API_BASE_URL=http://localhost:8000
VITE_AMAP_KEY=你的高德地图密钥
```

### 后端 (.env)
```
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO

AMAP_KEY=你的高德地图密钥
LLM_API_KEY=你的LLM服务密钥
UNSPLASH_ACCESS_KEY=你的Unsplash访问密钥
```

## 使用说明

1. **首页**
   - 输入目的地、旅行时间、兴趣偏好等信息
   - 点击"生成旅行计划"按钮

2. **结果页**
   - 查看智能生成的旅行计划
   - 在地图上查看行程路线
   - 点击景点查看详细信息
   - 使用"导出攻略"功能将计划保存为PDF

## 开发说明

### 前端开发
- 使用Vue 3的Composition API
- TypeScript确保类型安全
- Vite提供快速的开发体验
- Ant Design Vue提供UI组件

### 后端开发
- FastAPI提供高性能的API服务
- AI代理负责智能旅行计划生成
- 外部服务集成提供地图和图片支持

## 许可证

MIT License

## 联系方式

如有问题或建议，请联系项目维护者。

© 2025 HelloAgents智能旅行助手 基于HelloAgents框架