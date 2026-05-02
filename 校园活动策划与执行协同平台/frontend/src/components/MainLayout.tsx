import { Outlet, Link, useLocation } from 'react-router-dom'
import { Layout, Menu, Breadcrumb, theme } from 'antd'
import {
  DashboardOutlined,
  CalendarOutlined,
  ProjectOutlined,
  ExperimentOutlined,
  RobotOutlined,
  BookOutlined,
} from '@ant-design/icons'

const { Header, Content, Sider } = Layout

const MainLayout = () => {
  const location = useLocation()
  const {
    token: { colorBgContainer, borderRadiusLG },
  } = theme.useToken()

  const menuItems = [
    {
      key: '/dashboard',
      icon: <DashboardOutlined />,
      label: <Link to="/dashboard">控制台</Link>,
    },
    {
      key: '/activities',
      icon: <CalendarOutlined />,
      label: <Link to="/activities">活动管理</Link>,
    },
    {
      key: '/tasks',
      icon: <ProjectOutlined />,
      label: <Link to="/tasks">任务看板</Link>,
    },
    {
      key: '/experience',
      icon: <BookOutlined />,
      label: <Link to="/experience">经验库</Link>,
    },
    {
      key: '/agents',
      icon: <RobotOutlined />,
      label: <Link to="/agents">Agent监控</Link>,
    },
  ]

  const breadcrumbItems = [
    { title: '首页', href: '/' },
    ...(location.pathname !== '/dashboard'
      ? [{ title: location.pathname.slice(1).replace('/', ' > ') }]
      : []),
  ]

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', alignItems: 'center', color: 'white' }}>
        <div className="demo-logo" style={{ color: 'white', fontSize: '20px', fontWeight: 'bold', marginRight: '50px' }}>
          🎓 校园活动协同平台
        </div>
      </Header>
      <Layout>
        <Sider width={200} style={{ background: colorBgContainer }}>
          <Menu
            mode="inline"
            selectedKeys={[location.pathname]}
            style={{ height: '100%', borderRight: 0 }}
            items={menuItems}
          />
        </Sider>
        <Layout style={{ padding: '0 24px 24px' }}>
          <Breadcrumb style={{ margin: '16px 0' }} items={breadcrumbItems} />
          <Content
            style={{
              padding: 24,
              margin: 0,
              minHeight: 280,
              background: colorBgContainer,
              borderRadius: borderRadiusLG,
            }}
          >
            <Outlet />
          </Content>
        </Layout>
      </Layout>
    </Layout>
  )
}

export default MainLayout
