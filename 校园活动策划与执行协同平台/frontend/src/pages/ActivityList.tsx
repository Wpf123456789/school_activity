import { useEffect, useState } from 'react'
import { Table, Button, Tag, Space, Modal, Form, Input, Select, DatePicker, InputNumber, message } from 'antd'
import { PlusOutlined, PlayCircleOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { activityApi } from '../services/api'
import dayjs from 'dayjs'

const { RangePicker } = DatePicker

const ActivityList = () => {
  const [loading, setLoading] = useState(false)
  const [activities, setActivities] = useState([])
  const [modalVisible, setModalVisible] = useState(false)
  const [form] = Form.useForm()
  const navigate = useNavigate()

  useEffect(() => {
    loadActivities()
  }, [])

  const loadActivities = async () => {
    try {
      setLoading(true)
      const response = await activityApi.list({ limit: 100 })
      setActivities(response.data)
    } catch (error) {
      message.error('加载活动列表失败')
    } finally {
      setLoading(false)
    }
  }

  const handleCreate = async (values: any) => {
    try {
      const data = {
        ...values,
        start_time: values.timeRange[0].toISOString(),
        end_time: values.timeRange[1].toISOString(),
      }
      delete data.timeRange

      await activityApi.create(data)
      message.success('创建活动成功')
      setModalVisible(false)
      form.resetFields()
      loadActivities()
    } catch (error) {
      message.error('创建活动失败')
    }
  }

  const handleDelete = async (id: number) => {
    try {
      await activityApi.delete(id)
      message.success('删除活动成功')
      loadActivities()
    } catch (error) {
      message.error('删除活动失败')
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

  const columns = [
    {
      title: '活动名称',
      dataIndex: 'title',
      key: 'title',
      render: (text: string, record: any) => (
        <a onClick={() => navigate(`/activities/${record.id}`)}>{text}</a>
      ),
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
      title: '规模',
      dataIndex: 'scale',
      key: 'scale',
    },
    {
      title: '时间',
      key: 'time',
      render: (_: any, record: any) => (
        <>
          {dayjs(record.start_time).format('YYYY-MM-DD HH:mm')}
          <br />
          至 {dayjs(record.end_time).format('MM-DD HH:mm')}
        </>
      ),
    },
    {
      title: '地点',
      dataIndex: 'location',
      key: 'location',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => (
        <Tag color={getStatusColor(status)}>{getStatusText(status)}</Tag>
      ),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: any) => (
        <Space size="small">
          <Button
            type="link"
            icon={<PlayCircleOutlined />}
            onClick={() => navigate(`/workflow/${record.id}`)}
          >
            执行工作流
          </Button>
          <Button type="link" danger onClick={() => handleDelete(record.id)}>
            删除
          </Button>
        </Space>
      ),
    },
  ]

  return (
    <div>
      <div style={{ marginBottom: '16px', display: 'flex', justifyContent: 'space-between' }}>
        <h1>活动管理</h1>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setModalVisible(true)}>
          创建活动
        </Button>
      </div>

      <Table
        columns={columns}
        dataSource={activities}
        rowKey="id"
        loading={loading}
      />

      <Modal
        title="创建新活动"
        open={modalVisible}
        onCancel={() => {
          setModalVisible(false)
          form.resetFields()
        }}
        footer={null}
        width={600}
      >
        <Form form={form} layout="vertical" onFinish={handleCreate}>
          <Form.Item
            name="title"
            label="活动名称"
            rules={[{ required: true, message: '请输入活动名称' }]}
          >
            <Input placeholder="请输入活动名称" />
          </Form.Item>

          <Form.Item
            name="type"
            label="活动类型"
            rules={[{ required: true, message: '请选择活动类型' }]}
          >
            <Select placeholder="请选择活动类型">
              <Select.Option value="lecture">讲座</Select.Option>
              <Select.Option value="competition">比赛</Select.Option>
              <Select.Option value="meeting">班会</Select.Option>
              <Select.Option value="gala">晚会</Select.Option>
              <Select.Option value="exhibition">展览</Select.Option>
            </Select>
          </Form.Item>

          <Form.Item name="description" label="活动描述">
            <Input.TextArea rows={3} placeholder="请输入活动描述" />
          </Form.Item>

          <Form.Item
            name="timeRange"
            label="活动时间"
            rules={[{ required: true, message: '请选择活动时间' }]}
          >
            <RangePicker showTime style={{ width: '100%' }} />
          </Form.Item>

          <Form.Item name="location" label="活动地点">
            <Input placeholder="请输入活动地点" />
          </Form.Item>

          <Form.Item name="scale" label="预计规模">
            <InputNumber min={1} placeholder="请输入预计参与人数" style={{ width: '100%' }} />
          </Form.Item>

          <Form.Item name="budget" label="预算">
            <InputNumber min={0} placeholder="请输入预算金额" style={{ width: '100%' }} />
          </Form.Item>

          <Form.Item name="target_audience" label="目标受众">
            <Input placeholder="请输入目标受众" />
          </Form.Item>

          <Form.Item>
            <Space style={{ width: '100%', justifyContent: 'flex-end' }}>
              <Button onClick={() => setModalVisible(false)}>取消</Button>
              <Button type="primary" htmlType="submit">
                创建
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default ActivityList
