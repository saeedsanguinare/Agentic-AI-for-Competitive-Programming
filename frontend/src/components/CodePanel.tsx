// components/CodePanel.tsx — Generated C++ code viewer with execution

import { useState } from 'react';
import type { GeneratedCode } from '../types/pipeline';
import { executeCode } from '../services/api';

interface Props {
  code: GeneratedCode;
}

export default function CodePanel({ code }: Props) {
  const [testInput, setTestInput] = useState('');
  const [runResult, setRunResult] = useState<any>(null);
  const [running, setRunning] = useState(false);
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(code.source_code);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleRun = async () => {
    setRunning(true);
    setRunResult(null);
    try {
      const result = await executeCode(code.source_code, testInput);
      setRunResult(result);
    } catch (e: any) {
      setRunResult({ error: e.message });
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="card animate-slide-in">
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
        <div className="section-title" style={{ marginBottom: 0 }}>
          <span>⚙️</span> Generated C++17
          <span className="badge badge-gray">Iteration {code.iteration}</span>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button className="btn btn-ghost" style={{ padding: '6px 14px', fontSize: 12 }} onClick={handleCopy}>
            {copied ? '✓ Copied' : '📋 Copy'}
          </button>
        </div>
      </div>

      {/* Notes */}
      {code.implementation_notes && (
        <div style={{
          padding: '8px 12px',
          background: 'rgba(59,130,246,0.08)',
          border: '1px solid rgba(59,130,246,0.2)',
          borderRadius: 8,
          fontSize: 12,
          color: 'var(--color-text-dim)',
          marginBottom: 12,
          lineHeight: 1.5,
        }}>
          💡 {code.implementation_notes}
        </div>
      )}

      {/* Code */}
      <div style={{ position: 'relative' }}>
        <pre style={{
          background: '#0d1117',
          border: '1px solid var(--color-border)',
          borderRadius: 8,
          padding: 16,
          fontSize: 12,
          color: '#e6edf3',
          overflow: 'auto',
          lineHeight: 1.6,
          maxHeight: 400,
          margin: 0,
        }}>
          <code style={{ fontFamily: 'JetBrains Mono, monospace' }}>
            {highlightCpp(code.source_code)}
          </code>
        </pre>
      </div>

      {/* Run section */}
      <div style={{ marginTop: 14 }}>
        <div style={{ fontSize: 11, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
          Test Input
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <textarea
            value={testInput}
            onChange={e => setTestInput(e.target.value)}
            placeholder="Paste input here..."
            style={{
              flex: 1,
              background: 'var(--color-surface-2)',
              border: '1px solid var(--color-border)',
              borderRadius: 8,
              padding: '8px 12px',
              color: 'var(--color-text)',
              fontFamily: 'JetBrains Mono, monospace',
              fontSize: 12,
              resize: 'vertical',
              minHeight: 60,
              outline: 'none',
            }}
          />
          <button
            className="btn btn-primary"
            style={{ alignSelf: 'flex-start', padding: '8px 20px' }}
            onClick={handleRun}
            disabled={running}
          >
            {running ? '⟳ Running...' : '▶ Run'}
          </button>
        </div>

        {runResult && (
          <div style={{
            marginTop: 10,
            padding: 12,
            background: runResult.compilation_success === false
              ? 'rgba(239,68,68,0.08)'
              : runResult.exit_code === 0
              ? 'rgba(16,185,129,0.08)'
              : 'rgba(239,68,68,0.08)',
            border: `1px solid ${runResult.compilation_success === false
              ? 'rgba(239,68,68,0.3)'
              : runResult.exit_code === 0
              ? 'rgba(16,185,129,0.3)'
              : 'rgba(239,68,68,0.3)'}`,
            borderRadius: 8,
          }}>
            {runResult.compilation_success === false ? (
              <>
                <div style={{ fontSize: 11, fontWeight: 700, color: '#f87171', marginBottom: 6 }}>✗ Compilation Failed</div>
                <pre style={{ fontSize: 11, color: '#f87171', margin: 0 }}>{runResult.compilation_error}</pre>
              </>
            ) : (
              <>
                <div style={{ fontSize: 11, fontWeight: 700, color: runResult.exit_code === 0 ? '#34d399' : '#f87171', marginBottom: 6 }}>
                  {runResult.exit_code === 0 ? '✓ Success' : '✗ Runtime Error'} — {runResult.execution_time_ms}ms
                </div>
                {runResult.stdout && (
                  <pre style={{ fontSize: 12, color: 'var(--color-text)', margin: 0, background: 'var(--color-surface-2)', borderRadius: 6, padding: '6px 10px' }}>
                    {runResult.stdout}
                  </pre>
                )}
                {runResult.stderr && (
                  <pre style={{ fontSize: 11, color: '#f87171', margin: '6px 0 0' }}>{runResult.stderr}</pre>
                )}
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

// Very basic C++ syntax highlighter (colors keywords)
function highlightCpp(code: string): React.ReactNode {
  // Return as-is since proper syntax highlighting needs a library
  // This is just a plain pre — good enough for prototype
  return code;
}
