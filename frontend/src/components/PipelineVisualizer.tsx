// components/PipelineVisualizer.tsx — Horizontal pipeline flow visualization

import type { PipelineStage } from '../types/pipeline';

interface Props {
  stages: PipelineStage[];
  currentIteration: number;
  isRunning: boolean;
}

const statusColors: Record<string, string> = {
  pending: 'var(--color-text-muted)',
  running: 'var(--color-accent)',
  completed: 'var(--color-success)',
  failed: 'var(--color-error)',
};

const statusIcons: Record<string, string> = {
  pending: '○',
  running: '◉',
  completed: '✓',
  failed: '✗',
};

export default function PipelineVisualizer({ stages, currentIteration, isRunning }: Props) {
  return (
    <div style={{ background: 'var(--color-surface)', border: '1px solid var(--color-border)', borderRadius: 12, padding: '16px 20px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
        <span className="section-title" style={{ marginBottom: 0 }}>Pipeline Status</span>
        {currentIteration > 1 && (
          <span className="badge badge-yellow">Iteration {currentIteration}</span>
        )}
        {isRunning && (
          <span className="badge badge-blue">
            <span style={{ width: 6, height: 6, borderRadius: '50%', background: 'currentColor', display: 'inline-block', animation: 'pulse-glow 1.5s ease-in-out infinite' }} />
            Running
          </span>
        )}
      </div>

      {/* Horizontal pipeline */}
      <div style={{ display: 'flex', alignItems: 'center', gap: 0, overflowX: 'auto', paddingBottom: 4 }}>
        {stages.map((stage, i) => (
          <div key={stage.id} style={{ display: 'flex', alignItems: 'center' }}>
            {/* Stage node */}
            <div
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                gap: 6,
                minWidth: 90,
              }}
            >
              <div
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: '50%',
                  background: stage.status === 'running'
                    ? 'rgba(59,130,246,0.2)'
                    : stage.status === 'completed'
                    ? 'rgba(16,185,129,0.15)'
                    : stage.status === 'failed'
                    ? 'rgba(239,68,68,0.15)'
                    : 'rgba(100,116,139,0.1)',
                  border: `2px solid ${statusColors[stage.status]}`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 14,
                  color: statusColors[stage.status],
                  fontWeight: 700,
                  transition: 'all 0.3s',
                  animation: stage.status === 'running' ? 'pulse-glow 1.5s ease-in-out infinite' : undefined,
                  boxShadow: stage.status === 'running' ? '0 0 12px rgba(59,130,246,0.5)' : undefined,
                }}
              >
                {statusIcons[stage.status]}
              </div>
              <span style={{
                fontSize: 10,
                fontWeight: 600,
                color: statusColors[stage.status],
                textAlign: 'center',
                letterSpacing: '0.03em',
                lineHeight: 1.2,
              }}>
                {stage.shortLabel}
              </span>
            </div>

            {/* Arrow connector */}
            {i < stages.length - 1 && (
              <div style={{
                height: 2,
                width: 24,
                background: stages[i + 1].status !== 'pending'
                  ? 'var(--color-accent)'
                  : 'var(--color-border)',
                margin: '0 2px',
                marginBottom: 20,
                transition: 'background 0.3s',
                position: 'relative',
              }}>
                <span style={{
                  position: 'absolute',
                  right: -4,
                  top: -5,
                  color: stages[i + 1].status !== 'pending'
                    ? 'var(--color-accent)'
                    : 'var(--color-border)',
                  fontSize: 12,
                }}>▶</span>
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Feedback loop indicator */}
      {currentIteration > 1 && (
        <div style={{
          marginTop: 10,
          padding: '6px 12px',
          background: 'rgba(245,158,11,0.1)',
          border: '1px solid rgba(245,158,11,0.3)',
          borderRadius: 6,
          fontSize: 11,
          color: '#fbbf24',
          display: 'flex',
          alignItems: 'center',
          gap: 6,
        }}>
          ↩ Critic → Reasoning feedback loop active (iteration {currentIteration})
        </div>
      )}
    </div>
  );
}
