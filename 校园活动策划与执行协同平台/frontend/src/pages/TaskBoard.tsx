import { useEffect, useState } from 'react'
import { Card, Table, Tag, Progress, Row, Col, Statistic } from 'antd'
import { CheckCircleOutlined, ClockCircleOutlined, ExclamationCircleOutlined } from '@ant-design/icons'
import { activityApi } from '../services/api'

const TaskBoard = () => {
  const [loading, setLoading] = useState(false)
  const [activities, setActivities] = useState([])
  const [stats, setStats] = useState({
    total: 0,
    pending: 0,
    inProgress: 0,
    completed: 0,
  })

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      setLoading(true)
      const response = await activityApi.list({ limit: 100 })
      setActivities(response.data)
      
      setStats({
        total: response.data.length * 5,
        pending: response.data.filter((a: any) => a.status === 'planning').length * 3,
        inProgress: response.data.filter((a: any) => a.status === 'preparing').length * 2,
        completed: response.data.filter((a: any) => a.status === 'completed').length * 5,
      })
    } catch (error) {
      console.error('加载数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const columns = [
    {
      title: '活动名称',
      dataIndex: 'title',
      key: 'title',
    },
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (type: string) => {
        const types: Record<string, string> = {
          lecture: '讲座',
          competition: '比赛',
          meeting: '班会',
          gala: '晚会',
          exhibition: '展览',
        }
        return types[type] || type
      },
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const colors: Record<string, string> = {
          planning: 'blue',
          preparing: 'orange',
          executing: 'green',
          completed: 'gray',
        }
        const texts: Record<string, string> = {
          planning: '策划中',
          preparing: '准备中',
          executing: '执行中',
          completed: '已完成',
        }
        return <Tag color={colors[status]}>{texts[status]}</Tag>
      },
    },
    {
      title: '进度',
      key: 'progress',
      render: (_: any, record: any) => {
        const progressMap: Record<string, number> = {
          planning: 20,
          preparing: 50,
          executing: 80,
          completed: 100,
        }
        return <Progress percent={progressMap[record.status]} size="small" />
      },
    },
    {
      title: '开始时间',
      dataIndex: 'start_time',
      key: 'start_time',
      render: (time: string) => new Date(time).toLocaleDateString(),
    },
  ]

  return (
    <div>
      <h1 style={{ marginBottom: '24px' }}>任务看板</h1>

      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="总任务数"
              value={stats.total}
              prefix={<ClockCircleOutlined />}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="待处理"
              value={stats.pending}
              prefix={<ExclamationCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="进行中"
              value={stats.inProgress}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="已完成"
              value={stats.completed}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
      </Row>

      <Card title="活动任务列表">
        <Table
          columns={columns}
          dataSource={activities}
          rowKey="id"
          loading={loading}
        />
      </Card>
    </div>
  )
}

export default TaskBoard
