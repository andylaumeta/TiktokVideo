/**
 * 任务轮询 Hook
 * 定期查询任务状态直到完成或失败
 */
import { useState, useEffect, useCallback } from 'react';
import { api } from '@/services/api';

interface TaskStatus {
  id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed' | 'cancelled';
  current_stage: number;
  total_stages: number;
  progress_percentage: number;
  error_message?: string;
}

export function useTaskPolling(taskId: string | null, interval: number = 2000) {
  const [taskStatus, setTaskStatus] = useState<TaskStatus | null>(null);
  const [isPolling, setIsPolling] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchTaskStatus = useCallback(async () => {
    if (!taskId) return;

    try {
      const data = await api.getTaskStatus(taskId);
      setTaskStatus(data);

      // 如果任务完成或失败，停止轮询
      if (data.status === 'completed' || data.status === 'failed' || data.status === 'cancelled') {
        setIsPolling(false);
      }
    } catch (err) {
      console.error('Failed to fetch task status:', err);
      setError(err instanceof Error ? err.message : 'Unknown error');
      setIsPolling(false);
    }
  }, [taskId]);

  useEffect(() => {
    if (!taskId) {
      setIsPolling(false);
      return;
    }

    // 开始轮询
    setIsPolling(true);
    fetchTaskStatus();

    const intervalId = setInterval(() => {
      if (isPolling) {
        fetchTaskStatus();
      }
    }, interval);

    return () => {
      clearInterval(intervalId);
    };
  }, [taskId, interval, isPolling, fetchTaskStatus]);

  const startPolling = useCallback(() => {
    setIsPolling(true);
  }, []);

  const stopPolling = useCallback(() => {
    setIsPolling(false);
  }, []);

  return {
    taskStatus,
    isPolling,
    error,
    startPolling,
    stopPolling,
    refetch: fetchTaskStatus,
  };
}

