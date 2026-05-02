import { useEffect, useState } from 'react'
import { Card, Row, Col, Statistic, List, Tag, Spin } from 'antd'
import {
  CalendarOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  RobotOutlined,
} from '@ant-design/icons'
import { activityApi } from '../services/api'
import { Link } from 'react-router-dom'

const Dashboard = () => {
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState({
    total: 0,
    planning: 0,
    preparing: 0,
    executing: 0,
    completed: 0,
  })
  const [recentActivities, setRecentActivities] = useState([])

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      const response = await activityApi.list({ limit: 100 })
      const activities = response.data

      const statusCounts = {
        total: activities.length,
        planning: activities.filter((a: any) => a.status === 'planning').length,
        preparing: activities.filter((a: any) => a.status === 'preparing').length,
        executing: activities.filter((a: any) => a.status === 'executing').length,
        completed: activities.filter((a: any) => a.status === 'completed').length,
      }

      setStats(statusCounts)
      setRecentActivities(activities.slice(0, 5))
    } catch (error) {
      console.error('加载数据失败:', error)
    } finally {
      setLoading(false)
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
      <h1 style={{ marginBottom: '24px' }}>控制台</h1>

      <Row gutter={16} style={{ marginBottom: '24px' }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="活动总数"
              value={stats.total}
              prefix={<CalendarOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="策划中"
              value={stats.planning}
              prefix={<ExclamationCircleOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="准备中"
              value={stats.preparing}
              prefix={<CalendarOutlined />}
              valueStyle={{ color: '#faad14' }}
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

      <Row gutter={16}>
        <Col span={16}>
          <Card title="最近活动" extra={<Link to="/activities">查看全部</Link>}>
            <List
              itemLayout="horizontal"
              dataSource={recentActivities}
              renderItem={(item: any) => (
                <List.Item
                  actions={[
                    <Link to={`/activities/${item.id}`} key="detail">
                      查看详情
                    </Link>,
                  ]}
                >
                  <List.Item.Meta
                    avatar={<CalendarOutlined style={{ fontSize: '24px', color: '#1890ff' }} />}
                    title={<Link to={`/activities/${item.id}`}>{item.title}</Link>}
                    description={`${item.location || '待定'} | ${new Date(item.start_time).toLocaleDateString()}`}
                  />
                  <Tag color={getStatusColor(item.status)}>{getStatusText(item.status)}</Tag>
                </List.Item>
              )}
            />
          </Card>
        </Col>

        <Col span={8}>
          <Card title="平台概览">
            <div style={{ marginBottom: '16px' }}>
              <RobotOutlined style={{ fontSize: '32px', color: '#1890ff', marginBottom: '8px' }} />
              <div style={{ fontSize: '14px', color: '#666' }}>
                <div>多 Agent 协作系统</div>
                <div style={{ fontSize: '12px', color: '#999' }}>
                  6 个专业 Agent 协同工作
                </div>
              </div>
            </div>
            <div style={{ marginBottom: '16px' }}>
              <CheckCircleOutlined style={{ fontSize: '32px', color: '#52c41a', marginBottom: '8px' }} />
              <div style={{ fontSize: '14px', color: '#666' }}>
                <div>全周期管理</div>
                <div style={{ fontSize: '12px', color: '#999' }}>
                  从策划到复盘的完整支持
                </div>
              </div>
            </div>
            <div>
              <ExclamationCircleOutlined style={{ fontSize: '32px', color: '#faad14', marginBottom: '8px' }} />
              <div style={{ fontSize: '14px', color: '#666' }}>
                <div>智能风险识别</div>
                <div style={{ fontSize: '12px', color: '#999' }}>
                  提前预警潜在问题
                </div>
              </div>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default Dashboard
