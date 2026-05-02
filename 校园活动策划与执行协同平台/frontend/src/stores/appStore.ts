import { create } from 'zustand'

interface Activity {
  id: number
  title: string
  type: string
  description?: string
  target_audience?: string
  scale?: number
  budget?: number
  start_time: string
  end_time: string
  location?: string
  status: string
  created_at: string
}

interface WorkflowState {
  activityId: number | null
  currentPhase: string
  completedAgents: string[]
  results: Record<string, any>
  isExecuting: boolean
  error: string | null
}

interface AppStore {
  activities: Activity[]
  currentActivity: Activity | null
  workflowState: WorkflowState
  setActivities: (activities: Activity[]) => void
  setCurrentActivity: (activity: Activity | null) => void
  setWorkflowState: (state: Partial<WorkflowState>) => void
  resetWorkflow: () => void
}

export const useAppStore = create<AppStore>((set) => ({
  activities: [],
  currentActivity: null,
  workflowState: {
    activityId: null,
    currentPhase: '',
    completedAgents: [],
    results: {},
    isExecuting: false,
    error: null,
  },
  setActivities: (activities) => set({ activities }),
  setCurrentActivity: (activity) => set({ currentActivity: activity }),
  setWorkflowState: (state) =>
    set((prev) => ({
      workflowState: { ...prev.workflowState, ...state },
    })),
  resetWorkflow: () =>
    set({
      workflowState: {
        activityId: null,
        currentPhase: '',
        completedAgents: [],
        results: {},
        isExecuting: false,
        error: null,
      },
    }),
}))
