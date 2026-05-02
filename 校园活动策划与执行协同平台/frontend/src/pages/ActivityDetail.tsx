import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Descriptions, Tag, Button, Spin, message, Tabs, Table, List } from 'antd'
import {
  PlayCircleOutlined,
  ArrowLeftOutlined,
  CheckCircleOutlined,
  WarningOutlined,
} from '@ant-design/icons'
import { activityApi, workflowApi } from '../services/api'
import dayjs from 'dayjs'

const ActivityDetail = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [activity, setActivity] = useState<any>(null)
  const [workflowStatus, setWorkflowStatus] = useState<any>(null)

  useEffect(() => {
    if (id) {
      loadActivity()
      loadWorkflowStatus()
    }
  }, [id])

  const loadActivity = async () => {
    try {
      setLoading(true)
      const response = await activityApi.get(Number(id))
      setActivity(response.data)
    } catch (error) {
      message.error('加载活动详情失败')
    } finally {
      setLoading(false)
    }
  }

  const loadWorkflowStatus = async () => {
    try {
      const response = await workflowApi.getStatus(Number(id))
      setWorkflowStatus(response.data)
    } catch (error) {
      console.error('加载工作流状态失败:', error)
    }
  }

  const handleExecuteWorkflow = async () => {
    try {
      await workflowApi.execute(Number(id))
      message.success('工作流执行成功')
      loadWorkflowStatus()
    } catch (error) {
      message.error('工作流执行失败')
    }
  }

  const getStatusColor = (status: string) => {
    const colors: Record<string, string> = {
      planning: 'blue',
      preparing: 'orange',
      executing: 'green',
      completed: 'gray',
    }
    return colors[status] || 'default'
  }

  const getStatusText = (status: string) => {
    const texts: Record<string, string> = {
      planning: '策划中',
      preparing: '准备中',
      executing: '执行中',
      completed: '已完成',
    }
    return texts[status] || status
  }

  const getTypeText = (type: string) => {
    const types: Record<string, string> = {
      lecture: '讲座',
      competition: '比赛',
      meeting: '班会',
      gala: '晚会',
      exhibition: '展览',
    }
    return types[type] || type
  }

  const agentNames: Record<string, string> = {
    planner: '策划 Agent',
    flow: '流程拆解 Agent',
    task: '任务分配 Agent',
    risk: '风险分析 Agent',
    promo: '宣传文案 Agent',
    review: '复盘 Agent',
  }

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <div style={{ marginTop: '16px' }}>加载中...</div>
      </div>
    )
  }

  if (!activity) {
    return <div>活动不存在</div>
  }

  return (
    <div>
      <Button
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/activities')}
        style={{ marginBottom: '16px' }}
      >
        返回列表
      </Button>

      <Card
        title={activity.title}
        extra={
          <Button
            type="primary"
            icon={<PlayCircleOutlined />}
            onClick={handleExecuteWorkflow}
          >
            执行工作流
          </Button>
        }
      >
        <Descriptions column={2}>
          <Descriptions.Item label="活动类型">
            {getTypeText(activity.type)}
          </Descriptions.Item>
          <Descriptions.Item label="活动状态">
            <Tag color={getStatusColor(activity.status)}>
              {getStatusText(activity.status)}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="开始时间">
            {dayjs(activity.start_time).format('YYYY-MM-DD HH:mm')}
          </Descriptions.Item>
          <Descriptions.Item label="结束时间">
            {dayjs(activity.end_time).format('YYYY-MM-DD HH:mm')}
          </Descriptions.Item>
          <Descriptions.Item label="活动地点">
            {activity.location || '待定'}
          </Descriptions.Item>
          <Descriptions.Item label="预计规模">
            {activity.scale ? `${activity.scale} 人` : '未设置'}
          </Descriptions.Item>
          <Descriptions.Item label="预算">
            {activity.budget ? `¥${activity.budget}` : '未设置'}
          </Descriptions.Item>
          <Descriptions.Item label="目标受众">
            {activity.target_audience || '未设置'}
          </Descriptions.Item>
          <Descriptions.Item label="活动描述" span={2}>
            {activity.description || '暂无描述'}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card title="工作流执行状态" style={{ marginTop: '16px' }}>
        {workflowStatus ? (
          <>
            <div style={{ marginBottom: '16px' }}>
              <strong>完成进度：</strong>
              <div style={{ marginTop: '8px' }}>
                <div style={{ background: '#f0f0f0', borderRadius: '4px', height: '24px', width: '100%' }}>
                  <div
                    style={{
                      background: '#1890ff',
                      height: '100%',
                      borderRadius: '4px',
                      width: `${workflowStatus.progress}%`,
                      transition: 'width 0.3s',
                    }}
                  />
                </div>
                <div style={{ marginTop: '4px', fontSize: '12px', color: '#666' }}>
                  {workflowStatus.progress.toFixed(1)}%
                </div>
              </div>
            </div>

            <Tabs
              items={[
                {
                  key: 'agents',
                  label: '已完成的 Agent',
                  children: (
                    <List
                      size="small"
                      dataSource={workflowStatus.completed_agents}
                      renderItem={(agent: string) => (
                        <List.Item>
                          <CheckCircleOutlined style={{ color: '#52c41a', marginRight: '8px' }} />
                          {agentNames[agent] || agent}
                        </List.Item>
                      )}
                    />
                  ),
                },
                {
                  key: 'executions',
                  label: '执行记录',
                  children: (
                    <Table
                      size="small"
                      dataSource={workflowStatus.executions}
                      rowKey="execution_time"
                      columns={[
                        { title: 'Agent', dataIndex: 'agent_type' },
                        { title: '执行时间', dataIndex: 'execution_time' },
                        { title: '状态', dataIndex: 'status' },
                        { title: 'Token消耗', dataIndex: 'tokens_used' },
                      ]}
                    />
                  ),
                },
              ]}
            />
          </>
        ) : (
          <div style={{ textAlign: 'center', color: '#999' }}>
            暂无工作流执行记录
          </div>
        )}
      </Card>

      {workflowStatus && workflowStatus.completed_agents.length > 0 && (
        <Card title="快速操作" style={{ marginTop: '16px' }}>
          <Button
            onClick={() => navigate(`/workflow/${id}`)}
            style={{ marginRight: '8px' }}
          >
            查看工作流详情
          </Button>
          <Button onClick={() => navigate('/tasks')}>
            查看任务看板
          </Button>
        </Card>
      )}
    </div>
  )
}

export default ActivityDetail
