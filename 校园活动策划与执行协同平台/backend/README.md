# 校园活动策划与执行协同平台 - 后端服务

## 项目简介

这是一个基于多 Agent 协作的校园活动全生命周期管理平台，通过主控 Agent 统一调度策划 Agent、流程拆解 Agent、任务分配 Agent、风险分析 Agent、宣传文案 Agent 和复盘 Agent，实现活动从策划到复盘的完整智能协同。

## 技术栈

- **框架**: FastAPI + Uvicorn
- **AI Agent**: LangChain + 自定义 Agent 框架
- **数据库**: PostgreSQL + SQLAlchemy (异步)
- **Python**: 3.11+

## 项目结构

```
backend/
├── app/
│   ├── agents/              # Agent 实现
│   │   ├── base_agent.py           # 基础 Agent 类
│   │   ├── main_controller.py      # 主控 Agent
│   │   ├── planner_agent.py        # 策划 Agent
│   │   ├── flow_agent.py           # 流程拆解 Agent
│   │   ├── task_agent.py           # 任务分配 Agent
│   │   ├── risk_agent.py           # 风险分析 Agent
│   │   ├── promo_agent.py          # 宣传文案 Agent
│   │   └── review_agent.py         # 复盘 Agent
│   ├── api/                 # API 路由
│   │   ├── activities.py           # 活动管理接口
│   │   ├── workflow.py             # 工作流接口
│   │   └── agents.py               # Agent 管理接口
│   ├── core/                # 核心配置
│   │   ├── config.py              # 配置管理
│   │   ├── database.py            # 数据库连接
│   │   └── context_manager.py     # 上下文管理
│   ├── models/              # 数据模型
│   │   ├── database.py            # 数据库模型
│   │   └── schemas.py            # Pydantic 模型
│   ├── services/            # 业务服务
│   └── main.py              # 应用入口
├── tests/                   # 测试文件
└── requirements.txt        # 依赖包
```

## 快速开始

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/campus_activity
REDIS_URL=redis://localhost:6379/0
LLM_PROVIDER=openai
LLM_API_KEY=your_api_key_here
LLM_MODEL=gpt-4
```

### 3. 启动服务

```bash
# 开发模式
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. 访问 API 文档

打开浏览器访问：http://localhost:8000/docs

## API 接口

### 活动管理

- `POST /api/v1/activities/` - 创建活动
- `GET /api/v1/activities/` - 获取活动列表
- `GET /api/v1/activities/{id}` - 获取活动详情
- `PUT /api/v1/activities/{id}` - 更新活动
- `DELETE /api/v1/activities/{id}` - 删除活动

### 工作流执行

- `POST /api/v1/workflow/execute` - 执行完整工作流
- `POST /api/v1/workflow/execute-phase` - 执行单个阶段
- `GET /api/v1/workflow/status/{id}` - 获取工作流状态
- `POST /api/v1/workflow/tasks/sync` - 同步任务
- `POST /api/v1/workflow/risks/sync` - 同步风险点

### Agent 管理

- `GET /api/v1/agents/` - 列出所有 Agent
- `GET /api/v1/agents/{type}` - 获取 Agent 信息

## Agent 工作流程

### 完整流程

```
用户输入活动目标
    ↓
主控 Agent 调度
    ↓
┌─────────────────────────────────────┐
│ 1. 策划 Agent - 生成活动方案         │
│ 2. 流程拆解 Agent - 分解执行时间线    │
│ 3. 任务分配 Agent - 分配责任和资源    │
│ 4. 风险分析 Agent - 识别风险和预警    │
│ 5. 宣传文案 Agent - 生成推广材料      │
└─────────────────────────────────────┘
    ↓
主控 Agent 整合结果
    ↓
输出完整活动执行计划
```

### 单阶段执行

可以单独执行某个 Agent 阶段：

```bash
# 仅执行策划阶段
curl -X POST "http://localhost:8000/api/v1/workflow/execute-phase?phase=planning&activity_id=1"

# 仅执行风险分析
curl -X POST "http://localhost:8000/api/v1/workflow/execute-phase?phase=risk_analysis&activity_id=1"
```

## 数据库模型

### Activity (活动)
- 基本信息（标题、类型、描述）
- 时间地点（开始时间、结束时间、地点）
- 规模预算（参与人数、预算）
- 状态管理（策划中、准备中、执行中、已完成）

### Task (任务)
- 活动关联
- 任务信息（标题、描述、负责人）
- 时间和状态（截止时间、优先级、状态）
- 依赖关系（前置任务、资源需求）

### RiskPoint (风险点)
- 活动关联
- 风险信息（类型、描述、严重程度）
- 应对措施（缓解计划、状态跟踪）

### AgentExecution (Agent 执行记录)
- Agent 类型和输入输出
- 执行时间和 Token 消耗
- 状态和反馈

## 配置说明

### Token 预算管理

系统支持日均 60M+ Token 的长上下文处理：
- L1: 当前活动核心信息（常驻）
- L2: 近期任务与状态（活跃）
- L3: 历史活动经验（按需加载）
- L4: 通用知识库（向量检索）

### Agent 超时配置

- 默认超时: 300 秒
- 最大重试: 3 次
- 重试延迟: 5 秒

## 开发指南

### 添加新的 Agent

1. 继承 `BaseAgent` 类
2. 实现 `execute` 方法
3. 在 `__init__.py` 中注册 Agent

```python
from .base_agent import BaseAgent

class MyCustomAgent(BaseAgent):
    def __init__(self):
        super().__init__("我的Agent", "custom")

    def get_required_fields(self) -> list:
        return ["required_field1", "required_field2"]

    async def execute(self, input_data: dict, context: dict = None) -> dict:
        # 实现 Agent 逻辑
        result = {
            "output_field": "value",
            "tokens_used": 100
        }
        return await self.postprocess_output(result)
```

### 数据库迁移

使用 SQLAlchemy 的自动创建功能，数据库表会在应用启动时自动创建。

## 测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_agents.py

# 查看覆盖率
pytest --cov=app tests/
```

## 性能优化

1. **异步处理**: 所有数据库和 Agent 操作均为异步
2. **上下文压缩**: 自动压缩历史记录减少 Token 消耗
3. **缓存机制**: 支持 Redis 缓存常用数据
4. **连接池**: 数据库连接池优化

## 部署建议

1. **容器化**: 使用 Docker 进行容器化部署
2. **环境分离**: 开发、测试、生产环境隔离
3. **监控告警**: 配置 Token 使用监控和告警
4. **日志管理**: 集中式日志收集和分析

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或联系开发团队。
