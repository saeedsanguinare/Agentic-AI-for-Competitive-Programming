// components/ValidationPanel.tsx — Displays Module 5 output + iteration history

import type { ValidationResult, IterationRecord } from '../types/pipeline';

interface Props {
  validation: ValidationResult;
  iterations: IterationRecord[];
}

export default function ValidationPanel({ validation, iterations }: Props) {
  const passed = validation.status === 'PASS';

  return (
    <div className="card animate-slide-in">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 14 }}>
        <div className="section-title" style={{ marginBottom: 0 }}>
          <span>✅</span> Validation &amp; Critic
        </div>
        <span className={`badge ${passed ? 'badge-green' : 'badge-red'}`}>
          {validation.status}
        </span>
      </div>

      {/* Compilation status */}
      {validation.compilation && (
        <div style={{
          padding: '8px 12px',
          background: validation.compilation.success ? 'rgba(16,185,129,0.08)' : 'rgba(239,68,68,0.08)',
          border: `1px solid ${validation.compilation.success ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)'}`,
          borderRadius: 8,
          marginBottom: 12,
        }}>
          <span style={{ fontSize: 12, fontWeight: 600, color: validation.compilation.success ? '#34d399' : '#f87171' }}>
            {validation.compilation.success ? '✓ Compilation: OK' : '✗ Compilation: Failed'}
          </span>
          {!validation.compilation.success && validation.compilation.stderr && (
            <pre style={{ fontSize: 11, color: '#f87171', margin: '6px 0 0' }}>
              {validation.compilation.stderr.slice(0, 300)}
            </pre>
          )}
        </div>
      )}

      {/* Test results summary */}
      <div style={{ display: 'flex', gap: 12, marginBottom: 14 }}>
        <StatBox label="Passed" value={validation.tests_passed} color="success" />
        <StatBox label="Failed" value={validation.tests_failed} color="error" />
      </div>

      {/* Test details */}
      {validation.test_results.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            Test Results
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {validation.test_results.map((tr, i) => (
              <div key={i} style={{
                padding: '8px 12px',
                background: tr.passed ? 'rgba(16,185,129,0.06)' : 'rgba(239,68,68,0.06)',
                border: `1px solid ${tr.passed ? 'rgba(16,185,129,0.25)' : 'rgba(239,68,68,0.25)'}`,
                borderRadius: 8,
              }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: tr.passed ? 0 : 6 }}>
                  <span style={{ fontSize: 12, fontWeight: 600, color: tr.passed ? '#34d399' : '#f87171' }}>
                    {tr.passed ? '✓' : '✗'} {tr.label}
                  </span>
                  <span style={{ fontSize: 10, color: 'var(--color-text-muted)' }}>
                    {tr.execution_time_ms}ms
                  </span>
                </div>
                {!tr.passed && (
                  <div style={{ fontSize: 11, color: 'var(--color-text-muted)' }}>
                    {tr.error
                      ? <span style={{ color: '#f87171' }}>{tr.error.slice(0, 100)}</span>
                      : <span>Expected: <code>{tr.expected_output.slice(0, 50)}</code> | Got: <code>{tr.actual_output.slice(0, 50)}</code></span>
                    }
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Critic feedback */}
      {validation.critic_feedback.length > 0 && (
        <div style={{ marginBottom: 14 }}>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-warning)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            ⚠ Critic Feedback
          </div>
          <ul style={{ margin: 0, padding: '0 0 0 16px', display: 'flex', flexDirection: 'column', gap: 4 }}>
            {validation.critic_feedback.map((fb, i) => (
              <li key={i} style={{ fontSize: 12, color: 'var(--color-text-dim)', lineHeight: 1.5 }}>{fb}</li>
            ))}
          </ul>
        </div>
      )}

      {/* Iteration history */}
      {iterations.length > 0 && (
        <div>
          <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 10, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
            Iteration History
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {iterations.map((iter, i) => (
              <div key={i} style={{
                padding: '10px 14px',
                background: iter.validation_status === 'PASS'
                  ? 'rgba(16,185,129,0.08)'
                  : 'rgba(239,68,68,0.06)',
                border: `1px solid ${iter.validation_status === 'PASS'
                  ? 'rgba(16,185,129,0.3)'
                  : 'rgba(239,68,68,0.25)'}`,
                borderRadius: 8,
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 4 }}>
                  <span style={{ fontSize: 13, fontWeight: 700, color: iter.validation_status === 'PASS' ? '#34d399' : '#f87171' }}>
                    {iter.validation_status === 'PASS' ? '✅' : '❌'} Iteration {iter.iteration}
                  </span>
                  <span className={`badge ${iter.validation_status === 'PASS' ? 'badge-green' : 'badge-red'}`}>
                    {iter.validation_status}
                  </span>
                </div>
                {iter.reasoning_summary && (
                  <div style={{ fontSize: 12, color: 'var(--color-text-dim)', marginBottom: 4 }}>
                    {iter.reasoning_summary.slice(0, 120)}
                  </div>
                )}
                {iter.failure_reasons.length > 0 && (
                  <div style={{ fontSize: 11, color: '#f87171' }}>
                    {iter.failure_reasons[0].slice(0, 80)}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatBox({ label, value, color }: { label: string; value: number; color: 'success' | 'error' }) {
  return (
    <div style={{
      flex: 1,
      padding: '10px 14px',
      background: color === 'success' ? 'rgba(16,185,129,0.08)' : 'rgba(239,68,68,0.08)',
      border: `1px solid ${color === 'success' ? 'rgba(16,185,129,0.3)' : 'rgba(239,68,68,0.3)'}`,
      borderRadius: 8,
      textAlign: 'center',
    }}>
      <div style={{ fontSize: 24, fontWeight: 800, color: color === 'success' ? '#34d399' : '#f87171' }}>{value}</div>
      <div style={{ fontSize: 11, color: 'var(--color-text-muted)', fontWeight: 600 }}>{label}</div>
    </div>
  );
}
