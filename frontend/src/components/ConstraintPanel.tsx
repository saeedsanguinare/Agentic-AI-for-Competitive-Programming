// components/ConstraintPanel.tsx — Displays Module 1 output

import type { ConstraintAnalysis } from '../types/pipeline';

interface Props {
  analysis: ConstraintAnalysis;
}

export default function ConstraintPanel({ analysis }: Props) {
  return (
    <div className="card animate-slide-in">
      <div className="section-title">
        <span>📐</span> Constraint Analysis
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12, marginBottom: 16 }}>
        <InfoRow label="Problem Type" value={analysis.problem_type} accent />
        <InfoRow label="Required Complexity" value={analysis.required_complexity} accent />
        {analysis.n_bound != null && (
          <InfoRow label="N Bound" value={`N ≤ ${analysis.n_bound.toLocaleString()}`} />
        )}
        {analysis.time_limit_seconds != null && (
          <InfoRow label="Time Limit" value={`${analysis.time_limit_seconds}s`} />
        )}
        {analysis.memory_limit_mb != null && (
          <InfoRow label="Memory Limit" value={`${analysis.memory_limit_mb} MB`} />
        )}
      </div>

      {/* Feasible complexities */}
      {analysis.feasible_complexities.length > 0 && (
        <div style={{ marginBottom: 16 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            Complexity Analysis
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            {analysis.feasible_complexities.map((c, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <span style={{
                  width: 60,
                  fontSize: 12,
                  fontFamily: 'JetBrains Mono, monospace',
                  color: c.feasible ? 'var(--color-success)' : 'var(--color-error)',
                  fontWeight: 600,
                }}>
                  {c.notation}
                </span>
                <span style={{ fontSize: 10, color: c.feasible ? 'var(--color-success)' : 'var(--color-error)', marginRight: 4 }}>
                  {c.feasible ? '✓' : '✗'}
                </span>
                <span style={{ fontSize: 11, color: 'var(--color-text-muted)' }}>{c.reason}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Identified topics */}
      {analysis.identified_topics.length > 0 && (
        <div style={{ marginBottom: 12 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            Detected Topics
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
            {analysis.identified_topics.map((t, i) => (
              <span key={i} className="badge badge-blue">{t}</span>
            ))}
          </div>
        </div>
      )}

      {/* Summary */}
      {analysis.raw_summary && (
        <div style={{
          background: 'var(--color-surface-2)',
          borderRadius: 8,
          padding: 12,
          fontSize: 13,
          color: 'var(--color-text-dim)',
          lineHeight: 1.6,
          borderLeft: '3px solid var(--color-accent)',
        }}>
          {analysis.raw_summary}
        </div>
      )}

      {/* Edge cases */}
      {analysis.edge_cases.length > 0 && (
        <div style={{ marginTop: 12 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            Edge Cases to Consider
          </div>
          <ul style={{ margin: 0, padding: '0 0 0 16px', color: 'var(--color-text-muted)', fontSize: 12 }}>
            {analysis.edge_cases.map((e, i) => <li key={i}>{e}</li>)}
          </ul>
        </div>
      )}
    </div>
  );
}

function InfoRow({ label, value, accent }: { label: string; value: string; accent?: boolean }) {
  return (
    <div style={{ padding: '8px 12px', background: 'var(--color-surface-2)', borderRadius: 8, border: '1px solid var(--color-border)' }}>
      <div style={{ fontSize: 10, color: 'var(--color-text-muted)', fontWeight: 600, letterSpacing: '0.05em', textTransform: 'uppercase', marginBottom: 2 }}>{label}</div>
      <div style={{ fontSize: 14, color: accent ? 'var(--color-accent)' : 'var(--color-text)', fontWeight: accent ? 700 : 500, fontFamily: accent ? 'JetBrains Mono, monospace' : undefined }}>
        {value}
      </div>
    </div>
  );
}
