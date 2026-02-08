import React, { useState, useEffect } from 'react';
import TaskItem from '../TaskItem/TaskItem';
import { Task } from '../../types';
import apiClient from '../../services/api';

interface TaskListProps {
  tasks: Task[];
  onTasksUpdate: () => void;
}

const TaskList: React.FC<TaskListProps> = ({ tasks, onTasksUpdate }) => {
  const [loading, setLoading] = useState(false);

  const handleTaskToggle = async (taskId: string, completed: boolean) => {
    try {
      setLoading(true);
      // Call the API to toggle the task completion
      await apiClient.patch(`/api/v1/todos/${taskId}/toggle`);
      onTasksUpdate();
    } catch (error) {
      console.error('Error updating task:', error);
      setLoading(false);
    }
  };

  const handleTaskDelete = async (taskId: string) => {
    try {
      setLoading(true);
      // Call the API to delete the task
      await apiClient.delete(`/api/v1/todos/${taskId}`);
      onTasksUpdate();
    } catch (error) {
      console.error('Error deleting task:', error);
      setLoading(false);
    }
  };

  const handleTaskEdit = async (taskId: string, title: string, description: string) => {
    try {
      setLoading(true);
      // Call the API to update the task
      await apiClient.put(`/api/v1/todos/${taskId}`, {
        title,
        description,
      });
      onTasksUpdate();
    } catch (error) {
      console.error('Error updating task:', error);
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-4">Loading tasks...</div>;
  }

  if (tasks.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">No tasks yet</h2>
        <p className="text-gray-600">Add a new task to get started!</p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <div className="border-b border-gray-200">
        <h2 className="text-xl font-semibold text-gray-800 p-4">Your Tasks</h2>
      </div>
      <ul className="divide-y divide-gray-200">
        {tasks.map((task) => (
          <TaskItem
            key={task.id}
            task={task}
            onToggle={handleTaskToggle}
            onDelete={handleTaskDelete}
            onEdit={handleTaskEdit}
          />
        ))}
      </ul>
    </div>
  );
};

export default TaskList;