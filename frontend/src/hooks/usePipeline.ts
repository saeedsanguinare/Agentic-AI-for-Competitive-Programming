// hooks/usePipeline.ts — Pipeline state management hook

import { useState, useCallback, useRef } from 'react';
import type { PipelineState, PipelineStage, StageStatus } from '../types/pipeline';
import { startPipeline } from '../services/api';
import { v4 as uuidv4 } from 'uuid';

const INITIAL_STAGES: PipelineStage[] = [
  { id: 'constraint_analysis', label: 'Constraint Analyzer', shortLabel: 'Constraints', status: 'pending' },
  { id: 'retrieval', label: 'Strategy Retrieval', shortLabel: 'Retrieval', status: 'pending' },
  { id: 'reasoning', label: 'Reasoning & Planning', shortLabel: 'Planning', status: 'pending' },
  { id: 'code_generation', label: 'Code Generation', shortLabel: 'Code Gen', status: 'pending' },
  { id: 'validation', label: 'Validation & Critic', shortLabel: 'Validation', status: 'pending' },
];

// Map SSE event names to stage IDs
const EVENT_TO_STAGE: Record<string, string> = {
  constraint_analysis_started: 'constraint_analysis',
  constraint_analysis_completed: 'constraint_analysis',
  retrieval_started: 'retrieval',
  retrieval_completed: 'retrieval',
  reasoning_started: 'reasoning',
  reasoning_completed: 'reasoning',
  code_generation_started: 'code_generation',
  code_generation_completed: 'code_generation',
  validation_started: 'validation',
  validation_completed: 'validation',
};

export function usePipeline() {
  const [stages, setStages] = useState<PipelineStage[]>(INITIAL_STAGES.map(s => ({ ...s })));
  const [pipelineState, setPipelineState] = useState<PipelineState | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sessionId] = useState(() => uuidv4());
  const abortRef = useRef<(() => void) | null>(null);

  const resetStages = useCallback(() => {
    setStages(INITIAL_STAGES.map(s => ({ ...s, status: 'pending' as StageStatus })));
  }, []);

  const updateStageStatus = useCallback((stageId: string, status: StageStatus) => {
    setStages(prev => prev.map(s => s.id === stageId ? { ...s, status } : s));
  }, []);

  const solve = useCallback(async (statement: string, demoId: string | null = null) => {
    if (isRunning) return;

    setIsRunning(true);
    setError(null);
    setPipelineState(null);
    resetStages();

    try {
      const abort = await startPipeline(statement, sessionId, demoId, {
        onEvent: (event, data) => {
          // Update stage statuses
          if (event.endsWith('_started')) {
            const stageId = EVENT_TO_STAGE[event];
            if (stageId) updateStageStatus(stageId, 'running');
          } else if (event.endsWith('_completed')) {
            const stageId = EVENT_TO_STAGE[event];
            if (stageId) updateStageStatus(stageId, 'completed');
          } else if (event === 'iteration_failed') {
            // Reset validation to pending for next iteration
            updateStageStatus('validation', 'pending');
            updateStageStatus('reasoning', 'pending');
            updateStageStatus('code_generation', 'pending');
          } else if (event === 'error') {
            const stageId = (data as any).stage;
            if (stageId) updateStageStatus(stageId, 'failed');
          }

          // Merge state data
          if (Object.keys(data).length > 0) {
            setPipelineState(prev => ({ ...(prev || {} as PipelineState), ...data }));
          }

          if (event === 'pipeline_completed') {
            // Mark completed stages
            setStages(prev => prev.map(s =>
              s.status === 'running' ? { ...s, status: 'completed' } : s
            ));
          }
        },
        onError: (err) => {
          setError(err.message);
          setIsRunning(false);
        },
        onComplete: () => {
          setIsRunning(false);
        },
      });
      abortRef.current = abort;
    } catch (e: any) {
      setError(e.message || 'Failed to start pipeline');
      setIsRunning(false);
    }
  }, [isRunning, sessionId, resetStages, updateStageStatus]);

  const cancel = useCallback(() => {
    abortRef.current?.();
    setIsRunning(false);
  }, []);

  return { stages, pipelineState, isRunning, error, solve, cancel, sessionId };
}
