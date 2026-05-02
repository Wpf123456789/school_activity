import { useEffect, useState } from 'react'
import { Card, List, Tag, Empty, Spin } from 'antd'
import { BookOutlined, TagsOutlined } from '@ant-design/icons'

const ExperienceLibrary = () => {
  const [loading, setLoading] = useState(false)
  const [experiences, setExperiences] = useState([])

  useEffect(() => {
    loadExperiences()
  }, [])

  const loadExperiences = async () => {
    try {
      setLoading(true)
      setTimeout(() => {
        setExperiences([
          {
            id: 1,
            activity_type: 'lecture',
            title: '讲座类活动经验总结',
            content: '讲座类活动需要注意的几个关键点：1. 嘉宾邀请要提前沟通；2. 设备调试要充分；3. 互动环节设计要有趣。',
            tags: ['讲座', '嘉宾', '设备'],
            usage_count: 15,
          },
          {
            id: 2,
            activity_type: 'competition',
            title: '比赛类活动组织指南',
            content: '比赛活动需要重点关注：1. 评分标准要公平透明；2. 赛场布置要专业；3. 志愿者培训要到位。',
            tags: ['比赛', '评分', '志愿者'],
            usage_count: 23,
          },
          {
            id: 3,
            activity_type: 'gala',
            title: '晚会活动策划要点',
            content: '晚会成功的关键因素：1. 节目单编排要合理；2. 舞台灯光效果要专业；3. 观众互动环节要精彩。',
            tags: ['晚会', '舞台', '节目'],
            usage_count: 18,
          },
        ])
        setLoading(false)
      }, 500)
    } catch (error) {
      console.error('加载经验库失败:', error)
      setLoading(false)
    }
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

  const getTypeColor = (type: string) => {
    const colors: Record<string, string> = {
      lecture: 'blue',
      competition: 'purple',
      meeting: 'green',
      gala: 'orange',
      exhibition: 'cyan',
    }
    return colors[type] || 'default'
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
      <h1 style={{ marginBottom: '24px' }}>经验库</h1>

      <Card
        title="活动经验沉淀"
        extra={
          <div style={{ color: '#666', fontSize: '14px' }}>
            <BookOutlined style={{ marginRight: '8px' }} />
            共 {experiences.length} 条经验
          </div>
        }
      >
        {experiences.length > 0 ? (
          <List
            itemLayout="vertical"
            dataSource={experiences}
            renderItem={(item: any) => (
              <List.Item
                actions={[
                  <Tag key="type" color={getTypeColor(item.activity_type)}>
                    {getTypeText(item.activity_type)}
                  </Tag>,
                  <span key="usage" style={{ color: '#999', fontSize: '12px' }}>
                    使用 {item.usage_count} 次
                  </span>,
                ]}
              >
                <List.Item.Meta
                  title={<a>{item.title}</a>}
                  description={
                    <div>
                      <TagsOutlined style={{ marginRight: '8px' }} />
                      {item.tags?.map((tag: string) => (
                        <Tag key={tag} style={{ marginRight: '4px' }}>
                          {tag}
                        </Tag>
                      ))}
                    </div>
                  }
                />
                <div style={{ color: '#666', lineHeight: '1.8' }}>
                  {item.content}
                </div>
              </List.Item>
            )}
          />
        ) : (
          <Empty
            image={Empty.PRESENTED_IMAGE_SIMPLE}
            description="暂无经验数据"
          />
        )}
      </Card>

      <Card title="经验库价值" style={{ marginTop: '16px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '16px' }}>
          <div style={{ textAlign: 'center', padding: '16px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>📚</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>知识沉淀</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              活动经验自动沉淀，形成组织知识库
            </div>
          </div>
          <div style={{ textAlign: 'center', padding: '16px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>♻️</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>经验复用</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              优秀经验模板化，新活动直接调用
            </div>
          </div>
          <div style={{ textAlign: 'center', padding: '16px' }}>
            <div style={{ fontSize: '32px', marginBottom: '8px' }}>🚀</div>
            <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>效率提升</div>
            <div style={{ fontSize: '12px', color: '#666' }}>
              降低活动策划门槛，新手也能做得好
            </div>
          </div>
        </div>
      </Card>
    </div>
  )
}

export default ExperienceLibrary
