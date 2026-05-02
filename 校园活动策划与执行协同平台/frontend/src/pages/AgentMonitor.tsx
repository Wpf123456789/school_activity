import { useEffect, useState } from 'react'
import { Card, Row, Col, Statistic, Table, Tag, Spin, Progress } from 'antd'
import { RobotOutlined, ThunderboltOutlined, ClockCircleOutlined } from '@ant-design/icons'
import { agentApi } from '../services/api'

const AgentMonitor = () => {
  const [loading, setLoading] = useState(false)
  const [agents, setAgents] = useState<any[]>([])
  const [stats, setStats] = useState({
    totalExecutions: 0,
    totalTokens: 0,
    avgTokensPerExecution: 0,
  })

  useEffect(() => {
    loadAgents()
  }, [])

  const loadAgents = async () => {
    try {
      setLoading(true)
      const response = await agentApi.list()
      setAgents(response.data.agents)

      const totalExecutions = response.data.agents.reduce(
        (sum: number, agent: any) => sum + agent.stats.execution_count,
        0
      )
      const totalTokens = response.data.agents.reduce(
        (sum: number, agent: any) => sum + agent.stats.total_tokens,
        0
      )
      const avgTokensPerExecution =
        totalExecutions > 0 ? totalTokens / totalExecutions : 0

      setStats({
        totalExecutions,
        totalTokens,
        avgTokensPerExecution,
      })
    } catch (error) {
      console.error('加载Agent数据失败:', error)
      setAgents([
        {
          type: 'planner',
          name: '策划 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
        {
          type: 'flow',
          name: '流程拆解 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
        {
          type: 'task',
          name: '任务分配 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
        {
          type: 'risk',
          name: '风险分析 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
        {
          type: 'promo',
          name: '宣传文案 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
        {
          type: 'review',
          name: '复盘 Agent',
          stats: { execution_count: 0, total_tokens: 0 },
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const agentDescriptions: Record<string, string> = {
    planner: '生成活动策划方案，资源配置规划',
    flow: '分解活动流程，生成执行时间线',
    task: '分配任务和责任，优化资源协调',
    risk: '识别潜在风险，提供预警和应对',
    promo: '生成多渠道宣传文案和发布计划',
    review: '总结活动经验，生成复盘报告',
  }

  const agentIcons: Record<string, string> = {
    planner: '📝',
    flow: '📋',
    task: '👥',
    risk: '⚠️',
    promo: '📢',
    review: '📊',
  }

  const columns = [
    {
      title: 'Agent',
      key: 'agent',
      render: (_: any, record: any) => (
        <div>
          <div style={{ fontWeight: 'bold' }}>
            {agentIcons[record.type]} {record.name}
          </div>
          <div style={{ fontSize: '12px', color: '#666' }}>
            {agentDescriptions[record.type]}
          </div>
        </div>
      ),
    },
    {
      title: '执行次数',
      dataIndex: ['stats', 'execution_count'],
      key: 'execution_count',
    },
    {
      title: '总Token消耗',
      dataIndex: ['stats', 'total_tokens'],
      key: 'total_tokens',
      render: (tokens: number) => tokens.toLocaleString(),
    },
    {
      title: '平均Token/次',
      key: 'avg_tokens',
      render: (_: any, record: any) => {
        const avg =
          record.stats.execution_count > 0
            ? (record.stats.total_tokens / record.stats.execution_count).toFixed(0)
            : 0
        return avg
      },
    },
    {
      title: '状态',
      key: 'status',
      render: (_: any, record: any) => (
        <Tag color={record.stats.execution_count > 0 ? 'success' : 'default'}>
          {record.stats.execution_count > 0 ? '活跃' : '空闲'}
        </Tag>
      ),
    },
  ]

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <div style={{ marginTop: '16px' }}>加载中...</div>
      </div>
    )
  }

  return (
    <div>
      <h1 style={{ marginBottom: '24px' }}>Agent 监控</h1>

      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={8}>
          <Card>
            <Statistic
              title="Agent 总数"
              value={agents.length}
              prefix={<RobotOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="总执行次数"
              value={stats.totalExecutions}
              prefix={<ThunderboltOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic
              title="Token 总消耗"
              value={stats.totalTokens}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
              formatter={(value) => Number(value).toLocaleString()}
            />
          </Card>
        </Col>
      </Row>

      <Card title="Agent 列表">
        <Table
          columns={columns}
          dataSource={agents}
          rowKey="type"
          pagination={false}
        />
      </Card>

      <Card title="Token 消耗分析" style={{ marginTop: '16px' }}>
        <div style={{ marginBottom: '16px' }}>
          <div style={{ marginBottom: '8px' }}>日均 Token 预算使用情况</div>
          <Progress percent={Math.min((stats.totalTokens / 60000000) * 100, 100)} />
          <div style={{ fontSize: '12px', color: '#666', marginTop: '8px' }}>
            已使用: {stats.totalTokens.toLocaleString()} / 60,000,000
          </div>
        </div>
      </Card>

      <Card title="系统架构" style={{ marginTop: '16px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
          <div style={{ textAlign: 'center', padding: '16px', background: '#f0f0f0', borderRadius: '8px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>🎯</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>主控 Agent</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              协调调度各子 Agent
            </div>
          </div>
          <div style={{ textAlign: 'center', padding: '16px', background: '#e6f7ff', borderRadius: '8px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>🤖</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>6 个专业 Agent</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              策划/流程/任务/风险/文案/复盘
            </div>
          </div>
          <div style={{ textAlign: 'center', padding: '16px', background: '#f6ffed', borderRadius: '8px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>📦</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>长上下文管理</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              支持 60M+ Token/日
            </div>
          </div>
        </div>
      </Card>
    </div>
  )
}

export default AgentMonitor
