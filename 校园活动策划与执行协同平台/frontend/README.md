# 校园活动策划与执行协同平台 - 前端

## 项目简介

这是一个基于 React + TypeScript + Ant Design 的校园活动策划与执行协同平台前端应用，为学生组织提供活动全周期管理的可视化界面。

## 技术栈

- **框架**: React 18
- **语言**: TypeScript
- **UI 库**: Ant Design 5
- **状态管理**: Zustand
- **路由**: React Router 6
- **HTTP 客户端**: Axios
- **样式**: TailwindCSS
- **构建工具**: Vite

## 项目结构

```
frontend/
├── src/
│   ├── components/          # 通用组件
│   │   └── MainLayout.tsx    # 主布局
│   ├── pages/                # 页面组件
│   │   ├── Dashboard.tsx     # 控制台
│   │   ├── ActivityList.tsx  # 活动列表
│   │   ├── ActivityDetail.tsx # 活动详情
│   │   ├── WorkflowExecute.tsx # 工作流执行
│   │   ├── TaskBoard.tsx     # 任务看板
│   │   ├── ExperienceLibrary.tsx # 经验库
│   │   └── AgentMonitor.tsx  # Agent 监控
│   ├── services/             # API 服务
│   │   └── api.ts            # API 接口封装
│   ├── stores/               # 状态管理
│   │   └── appStore.ts       # 应用状态
│   ├── App.tsx              # 应用入口
│   ├── main.tsx             # React 入口
│   └── index.css            # 全局样式
├── package.json
├── vite.config.ts
├── tsconfig.json
├── tailwind.config.js
└── README.md
```

## 功能特性

### 1. 控制台 (Dashboard)
- 活动统计概览
- 最近活动列表
- 平台特性展示

### 2. 活动管理
- 活动列表查看
- 创建新活动
- 活动详情查看
- 活动状态管理

### 3. 工作流执行
- 完整工作流一键执行
- 单阶段执行控制
- 执行进度可视化
- 执行记录追踪

### 4. 任务看板
- 任务进度追踪
- 多状态任务管理
- 活动任务统计

### 5. 经验库
- 活动经验沉淀
- 经验分类展示
- 经验复用指导

### 6. Agent 监控
- Agent 列表展示
- 执行统计监控
- Token 消耗分析
- 系统架构展示

## 快速开始

### 1. 安装依赖

```bash
cd frontend
npm install
```

### 2. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

### 3. 构建生产版本

```bash
npm run build
```

## API 配置

前端配置了代理，将 `/api` 请求转发到后端服务：

```typescript
// vite.config.ts
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
},
```

确保后端服务运行在 http://localhost:8000

## 页面路由

- `/dashboard` - 控制台
- `/activities` - 活动列表
- `/activities/:id` - 活动详情
- `/workflow/:id` - 工作流执行
- `/tasks` - 任务看板
- `/experience` - 经验库
- `/agents` - Agent 监控

## 主要依赖

```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "react-router-dom": "^6.21.0",
  "antd": "^5.12.5",
  "@ant-design/icons": "^5.2.6",
  "axios": "^1.6.2",
  "dayjs": "^1.11.10",
  "zustand": "^4.4.7"
}
```

## 开发指南

### 添加新页面

1. 在 `src/pages/` 创建页面组件
2. 在 `App.tsx` 中添加路由
3. 在 `MainLayout.tsx` 中添加菜单项

```typescript
// src/pages/NewPage.tsx
import { Card } from 'antd'

const NewPage = () => {
  return (
    <Card>
      <h1>新页面</h1>
    </Card>
  )
}

export default NewPage
```

### 添加 API 接口

在 `src/services/api.ts` 中添加：

```typescript
export const newApi = {
  getData: (id: number) => api.get(`/endpoint/${id}`),
  createData: (data: any) => api.post('/endpoint', data),
}
```

### 状态管理

使用 Zustand 进行状态管理：

```typescript
import { useAppStore } from '../stores/appStore'

const MyComponent = () => {
  const { activities, setActivities } = useAppStore()
  // ...
}
```

## 组件使用示例

### 使用 Ant Design 组件

```typescript
import { Button, Table, Modal } from 'antd'

const MyComponent = () => {
  return (
    <div>
      <Button type="primary">按钮</Button>
      <Table columns={columns} dataSource={data} />
      <Modal title="弹窗">内容</Modal>
    </div>
  )
}
```

### 使用 Tailwind CSS

```typescript
<div className="p-4 m-4 bg-white rounded shadow">
  <h1 className="text-2xl font-bold">标题</h1>
</div>
```

## 注意事项

1. **API 代理**: 开发环境下，API 请求会自动代理到后端
2. **CORS**: 后端已配置 CORS，允许前端访问
3. **Token 管理**: Token 消耗统计已在 Agent 监控页面展示
4. **错误处理**: API 错误会自动提示用户

## 许可证

MIT License

## 联系方式

项目维护者：[你的名字]
邮箱：[your.email@example.com]
