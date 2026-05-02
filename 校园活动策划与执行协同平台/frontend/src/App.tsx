import { Routes, Route, Navigate } from 'react-router-dom'
import MainLayout from './components/MainLayout'
import Dashboard from './pages/Dashboard'
import ActivityList from './pages/ActivityList'
import ActivityDetail from './pages/ActivityDetail'
import WorkflowExecute from './pages/WorkflowExecute'
import TaskBoard from './pages/TaskBoard'
import ExperienceLibrary from './pages/ExperienceLibrary'
import AgentMonitor from './pages/AgentMonitor'

function App() {
  return (
    <Routes>
      <Route path="/" element={<MainLayout />}>
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="activities" element={<ActivityList />} />
        <Route path="activities/:id" element={<ActivityDetail />} />
        <Route path="workflow/:id" element={<WorkflowExecute />} />
        <Route path="tasks" element={<TaskBoard />} />
        <Route path="experience" element={<ExperienceLibrary />} />
        <Route path="agents" element={<AgentMonitor />} />
      </Route>
    </Routes>
  )
}

export default App
