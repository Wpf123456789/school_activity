import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Card, Steps, Button, Spin, message, Collapse, Tag, Space, Divider, Row, Col } from 'antd'
import {
  ArrowLeftOutlined,
  CheckCircleOutlined,
  LoadingOutlined,
  PlayCircleOutlined,
} from '@ant-design/icons'
import { workflowApi } from '../services/api'

const WorkflowExecute = () => {
  const { id } = useParams()
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [workflowStatus, setWorkflowStatus] = useState<any>(null)
  const [executingPhase, setExecutingPhase] = useState<string | null>(null)

  useEffect(() => {
    if (id) {
      loadWorkflowStatus()
    }
  }, [id])

  const loadWorkflowStatus = async () => {
    try {
      const response = await workflowApi.getStatus(Number(id))
      setWorkflowStatus(response.data)
    } catch (error) {
      console.error('加载工作流状态失败:', error)
    }
  }

  const handleExecutePhase = async (phase: string) => {
    try {
      setExecutingPhase(phase)
      await workflowApi.executePhase(Number(id), phase)
      message.success(`${phase} 执行成功`)
      await loadWorkflowStatus()
    } catch (error) {
      message.error(`${phase} 执行失败`)
    } finally {
      setExecutingPhase(null)
    }
  }

  const phases = [
    { key: 'planning', title: '策划', description: '生成活动方案' },
    { key: 'flow_breakdown', title: '流程拆解', description: '分解执行时间线' },
    { key: 'task_assignment', title: '任务分配', description: '分配责任和资源' },
    { key: 'risk_analysis', title: '风险分析', description: '识别风险和预警' },
    { key: 'promotion', title: '宣传文案', description: '生成推广材料' },
  ]

  const getPhaseStatus = (phaseKey: string) => {
    if (!workflowStatus) return 'wait'
    if (workflowStatus.completed_agents.includes(phaseKey)) return 'finish'
    return 'wait'
  }

  const currentStep = workflowStatus?.completed_agents?.length || 0

  if (!workflowStatus) {
    return (
      <div style={{ textAlign: 'center', padding: '50px' }}>
        <Spin size="large" />
        <div style={{ marginTop: '16px' }}>加载中...</div>
      </div>
    )
  }

  return (
    <div>
      <Button
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate(`/activities/${id}`)}
        style={{ marginBottom: '16px' }}
      >
        返回活动详情
      </Button>

      <Card title="工作流执行进度">
        <Steps current={currentStep} items={phases.map((phase) => ({
          title: phase.title,
          description: phase.description,
          status: getPhaseStatus(phase.key),
          icon: getPhaseStatus(phase.key) === 'finish' 
            ? <CheckCircleOutlined /> 
            : executingPhase === phase.key 
              ? <LoadingOutlined /> 
              : undefined,
        }))} />
      </Card>

      <Row gutter={16} style={{ marginTop: '16px' }}>
        <Col span={16}>
          <Card title="阶段详情">
            <Collapse
              items={phases.map((phase) => ({
                key: phase.key,
                label: (
                  <Space>
                    {phase.title}
                    {getPhaseStatus(phase.key) === 'finish' && (
                      <Tag color="success">已完成</Tag>
                    )}
                    {executingPhase === phase.key && (
                      <Tag color="processing">执行中</Tag>
                    )}
                  </Space>
                ),
                children: (
                  <div>
                    <p>{phase.description}</p>
                    <Divider />
                    <Space>
                      {!workflowStatus.completed_agents.includes(phase.key) && (
                        <Button
                          type="primary"
                          icon={<PlayCircleOutlined />}
                          loading={executingPhase === phase.key}
                          onClick={() => handleExecutePhase(phase.key)}
                        >
                          执行 {phase.title}
                        </Button>
                      )}
                      {workflowStatus.completed_agents.includes(phase.key) && (
                        <Tag color="success">✓ 已完成</Tag>
                      )}
                    </Space>
                  </div>
                ),
              }))}
            />
          </Card>
        </Col>

        <Col span={8}>
          <Card title="执行统计">
            <div style={{ marginBottom: '16px' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#1890ff' }}>
                {workflowStatus.completed_agents?.length || 0}
              </div>
              <div style={{ color: '#666' }}>已完成阶段</div>
            </div>
            <div style={{ marginBottom: '16px' }}>
              <div style={{ fontSize: '24px', fontWeight: 'bold', color: '#52c41a' }}>
                {workflowStatus.progress?.toFixed(1)}%
              </div>
              <div style={{ color: '#666' }}>完成进度</div>
            </div>
            <Divider />
            <div style={{ fontSize: '12px', color: '#999' }}>
              <div>共 {phases.length} 个阶段</div>
              <div>预计耗时：约 30-60 秒</div>
            </div>
          </Card>

          <Card title="执行记录" style={{ marginTop: '16px' }}>
            {workflowStatus.executions?.length > 0 ? (
              <div>
                {workflowStatus.executions.slice(0, 5).map((exec: any, index: number) => (
                  <div key={index} style={{ marginBottom: '8px', fontSize: '12px' }}>
                    <div style={{ color: '#666' }}>
                      {exec.agent_type}
                    </div>
                    <div style={{ color: '#999' }}>
                      {new Date(exec.execution_time).toLocaleString()}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ color: '#999', textAlign: 'center' }}>
                暂无执行记录
              </div>
            )}
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default WorkflowExecute
