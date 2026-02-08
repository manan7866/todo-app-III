'use client'

import { useState, useEffect } from 'react'
import { useAuth } from '../../components/Auth/AuthProvider'
import TaskList from '../../components/TaskList/TaskList'
import TaskForm from '../../components/TaskForm/TaskForm'
import apiClient from '../../services/api'
import { connectWebSocket, subscribeToTaskUpdates } from '../../services/chat'

export default function DashboardPage() {
  const { user, logout } = useAuth()
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (user) {
      // Load tasks when user is authenticated
      loadTasks()

      // Setup WebSocket connection for real-time updates
      const ws = connectWebSocket(user.id)

      const unsubscribe = subscribeToTaskUpdates((data) => {
        console.log('Received task update in dashboard:', data)

        // Refresh tasks when we receive updates
        if (data.type === 'task_update') {
          loadTasks() // Reload tasks to reflect changes
        }
      })

      // Cleanup on unmount
      return () => {
        unsubscribe()
      }
    }
  }, [user])

  const loadTasks = async () => {
    try {
      setLoading(true)
      const response = await apiClient.get('/api/v1/todos/')
      setTasks(response.data.map((todo: any) => ({
        id: todo.id,
        title: todo.title,
        description: todo.description,
        completed: todo.is_completed,
        user_id: user?.id || '',
        created_at: todo.created_at,
        updated_at: todo.updated_at
      })))
    } catch (error) {
      console.error('Error loading tasks:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="text-xl">Loading...</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-gray-900">Todo Dashboard</h1>
          <div className="flex items-center space-x-4">
            <span className="text-gray-700">Welcome, {user?.name || user?.email}</span>
            <button
              onClick={handleLogout}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium"
            >
              Logout
            </button>
          </div>
        </div>
      </header>
      <main className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="md:col-span-1">
            <TaskForm onTaskCreated={() => loadTasks()} />
          </div>
          <div className="md:col-span-2">
            <TaskList tasks={tasks} onTasksUpdate={() => loadTasks()} />
          </div>
        </div>
      </main>
    </div>
  )
}