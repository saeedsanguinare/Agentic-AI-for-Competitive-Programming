// pages/ComparisonPage.tsx — Architectural comparison: Framework vs One-Shot LLM

export default function ComparisonPage() {
  return (
    <div style={{ maxWidth: 1000, margin: '0 auto', paddingBottom: 40 }}>
      {/* Header notice */}
      <div style={{
        padding: '12px 16px',
        background: 'rgba(245,158,11,0.1)',
        border: '1px solid rgba(245,158,11,0.3)',
        borderRadius: 10,
        fontSize: 12,
        color: '#fbbf24',
        marginBottom: 24,
        lineHeight: 1.5,
      }}>
        ℹ️ <strong>Research Integrity Note:</strong> This is an <em>architectural comparison</em>. 
        The metrics shown describe the structure of the two approaches. 
        No performance benchmarks are fabricated or claimed without experimental evidence.
      </div>

      <h2 style={{ fontSize: 22, fontWeight: 800, marginBottom: 4, color: 'var(--color-text)' }}>
        Framework vs. One-Shot LLM
      </h2>
      <p style={{ color: 'var(--color-text-muted)', fontSize: 13, marginBottom: 28 }}>
        The same problem — two radically different architectures.
      </p>

      {/* Side-by-side comparison */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 32 }}>
        {/* One-shot LLM */}
        <div className="card" style={{ borderColor: 'rgba(100,116,139,0.4)' }}>
          <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--color-text-muted)', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontSize: 20 }}>🤖</span>
            One-Shot LLM
          </div>
          <FlowDiagram steps={[
            { label: 'Problem Statement', color: 'gray' },
            { label: 'Single LLM Call', color: 'gray' },
            { label: 'Code Output', color: 'gray' },
          ]} />
          <div style={{ marginTop: 16 }}>
            <Metric label="Reasoning Stages" value="1" dim />
            <Metric label="Constraint Analysis" value="None" dim />
            <Metric label="Strategy Retrieval" value="None" dim />
            <Metric label="Validation" value="None" dim />
            <Metric label="Execution Feedback" value="None" dim />
            <Metric label="Iterative Refinement" value="None" dim />
            <Metric label="Structured Plan" value="Not exposed" dim />
            <Metric label="Observability" value="Black box" dim />
          </div>
        </div>

        {/* Proposed Framework */}
        <div className="card" style={{ borderColor: 'rgba(59,130,246,0.4)' }}>
          <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--color-accent)', marginBottom: 16, display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontSize: 20 }}>⚡</span>
            Proposed Agentic Framework
          </div>
          <FlowDiagram steps={[
            { label: 'Problem Statement', color: 'blue' },
            { label: 'Constraint Analysis', color: 'blue' },
            { label: 'RAG Strategy Retrieval', color: 'blue' },
            { label: 'Reasoning & Planning', color: 'blue' },
            { label: 'Code Generation', color: 'blue' },
            { label: 'C++ Compilation', color: 'blue' },
            { label: 'Execution & Testing', color: 'blue' },
            { label: 'Validation & Critic', color: 'blue' },
            { label: 'Iterative Revision ↩', color: 'yellow' },
            { label: 'Validated Solution', color: 'green' },
          ]} />
          <div style={{ marginTop: 16 }}>
            <Metric label="Reasoning Stages" value="5 modules" accent />
            <Metric label="Constraint Analysis" value="Deterministic + LLM" accent />
            <Metric label="Strategy Retrieval" value="Semantic RAG (ChromaDB)" accent />
            <Metric label="Validation" value="Real execution (g++)" accent />
            <Metric label="Execution Feedback" value="stdout/stderr/exit code" accent />
            <Metric label="Iterative Refinement" value="Up to 3 iterations" accent />
            <Metric label="Structured Plan" value="Exposed as JSON" accent />
            <Metric label="Observability" value="Full audit trail" accent />
          </div>
        </div>
      </div>

      {/* Key differentiators */}
      <div className="card" style={{ marginBottom: 24 }}>
        <div className="section-title">Key Architectural Differentiators</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 14 }}>
          {[
            {
              icon: '📐',
              title: 'Constraint-Aware Planning',
              desc: 'The system derives complexity requirements from N bounds before choosing an algorithm, preventing O(N²) solutions when O(N log N) is required.',
            },
            {
              icon: '🔍',
              title: 'Retrieval-Augmented Strategy',
              desc: 'A semantic knowledge base of 20+ algorithm strategies is queried with vector similarity, grounding algorithm selection in documented patterns.',
            },
            {
              icon: '📋',
              title: 'Structured Reasoning',
              desc: 'The reasoning plan (state, transition, pseudocode) is produced as structured JSON before code generation, enforcing a separation of concerns.',
            },
            {
              icon: '⚙️',
              title: 'Real Execution Sandbox',
              desc: 'Generated C++ is actually compiled with g++ and executed against test cases. Failures produce real stderr, not simulated results.',
            },
            {
              icon: '🔁',
              title: 'Iterative Refinement Loop',
              desc: 'When validation fails, the critic diagnoses the root cause and feeds structured feedback back to the reasoning agent for revision.',
            },
            {
              icon: '📊',
              title: 'Full Observability',
              desc: 'Every stage produces structured output visible in the UI. The execution trace logs all agent actions with timestamps.',
            },
          ].map((item, i) => (
            <div key={i} style={{
              padding: '14px',
              background: 'var(--color-surface-2)',
              border: '1px solid var(--color-border)',
              borderRadius: 10,
            }}>
              <div style={{ fontSize: 24, marginBottom: 8 }}>{item.icon}</div>
              <div style={{ fontSize: 13, fontWeight: 700, color: 'var(--color-text)', marginBottom: 6 }}>{item.title}</div>
              <div style={{ fontSize: 11, color: 'var(--color-text-muted)', lineHeight: 1.6 }}>{item.desc}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Instrumentation note */}
      <div className="card" style={{ borderColor: 'rgba(16,185,129,0.3)' }}>
        <div className="section-title" style={{ color: 'var(--color-success)' }}>📊 Prototype Instrumentation</div>
        <p style={{ fontSize: 13, color: 'var(--color-text-dim)', lineHeight: 1.6, margin: 0 }}>
          Each pipeline run produces the following measurable quantities available for benchmarking:
        </p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 10, marginTop: 14 }}>
          {[
            'Total pipeline duration (seconds)',
            'Number of reasoning iterations',
            'Number of generated code candidates',
            'Compilation success/failure rate',
            'Sample test cases passed/failed',
            'Edge case pass rate',
            'Complexity validation result',
            'Critic feedback items generated',
            'Final validation status (PASS/FAIL)',
          ].map((m, i) => (
            <div key={i} style={{
              padding: '8px 10px',
              background: 'rgba(16,185,129,0.06)',
              borderRadius: 6,
              fontSize: 11,
              color: 'var(--color-text-dim)',
              border: '1px solid rgba(16,185,129,0.15)',
            }}>
              ✓ {m}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function FlowDiagram({ steps }: { steps: { label: string; color: string }[] }) {
  const colorMap: Record<string, string> = {
    blue: 'rgba(59,130,246,0.2)',
    green: 'rgba(16,185,129,0.2)',
    yellow: 'rgba(245,158,11,0.2)',
    gray: 'rgba(100,116,139,0.15)',
  };
  const textMap: Record<string, string> = {
    blue: '#60a5fa',
    green: '#34d399',
    yellow: '#fbbf24',
    gray: '#94a3b8',
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 0 }}>
      {steps.map((step, i) => (
        <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <div style={{
            width: '100%',
            padding: '6px 10px',
            background: colorMap[step.color],
            borderRadius: 6,
            fontSize: 11,
            fontWeight: 600,
            color: textMap[step.color],
            textAlign: 'center',
          }}>
            {step.label}
          </div>
          {i < steps.length - 1 && (
            <div style={{ fontSize: 10, color: 'var(--color-border-bright)', lineHeight: 1 }}>↓</div>
          )}
        </div>
      ))}
    </div>
  );
}

function Metric({ label, value, accent, dim }: { label: string; value: string; accent?: boolean; dim?: boolean }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', padding: '5px 0', borderBottom: '1px solid var(--color-border)' }}>
      <span style={{ fontSize: 12, color: 'var(--color-text-muted)' }}>{label}</span>
      <span style={{
        fontSize: 12,
        fontWeight: 600,
        color: accent ? 'var(--color-success)' : dim ? 'var(--color-text-muted)' : 'var(--color-text)',
      }}>
        {value}
      </span>
    </div>
  );
}
