// types/pipeline.ts — Shared TypeScript types matching the Python Pydantic models

export type StageStatus = 'pending' | 'running' | 'completed' | 'failed';
export type FinalStatus = 'pending' | 'running' | 'pass' | 'fail' | 'error';

export interface ComplexityOption {
  notation: string;
  feasible: boolean;
  reason: string;
}

export interface ConstraintAnalysis {
  problem_type: string;
  n_bound: number | null;
  m_bound: number | null;
  required_complexity: string;
  feasible_complexities: ComplexityOption[];
  identified_topics: string[];
  edge_cases: string[];
  variables: Record<string, string>;
  raw_summary: string;
  time_limit_seconds: number | null;
  memory_limit_mb: number | null;
  algorithmic_restrictions: string[];
}

export interface RetrievedStrategy {
  name: string;
  description: string;
  when_to_use: string;
  complexity: string;
  similarity_score: number;
  typical_signals: string[];
}

export interface StrategyRetrieval {
  selected_strategy: string;
  selection_rationale: string;
  retrieved: RetrievedStrategy[];
}

export interface ReasoningPlan {
  interpretation: string;
  key_observation: string;
  algorithm: string;
  why_algorithm_fits: string;
  state_definition: string;
  transition: string;
  data_structures: string[];
  pseudocode: string;
  time_complexity: string;
  space_complexity: string;
  edge_cases: string[];
  potential_pitfalls: string[];
}

export interface GeneratedCode {
  source_code: string;
  language: string;
  implementation_notes: string;
  iteration: number;
}

export interface TestResult {
  label: string;
  input: string;
  expected_output: string;
  actual_output: string;
  passed: boolean;
  execution_time_ms: number;
  error: string;
}

export interface CompilationInfo {
  success: boolean;
  stderr: string;
}

export interface ValidationResult {
  status: 'PASS' | 'FAIL' | 'ERROR' | 'TIMEOUT';
  tests_passed: number;
  tests_failed: number;
  complexity_check_passed: boolean;
  complexity_check_notes: string;
  code_review_issues: string[];
  critic_feedback: string[];
  compilation: CompilationInfo | null;
  test_results: TestResult[];
  iteration: number;
}

export interface IterationRecord {
  iteration: number;
  status: string;
  reasoning_summary: string;
  validation_status: string;
  failure_reasons: string[];
  critic_feedback: string[];
}

export interface PipelineState {
  session_id: string;
  iteration_number: number;
  final_status: FinalStatus;
  pipeline_log: string[];
  constraint_analysis?: ConstraintAnalysis;
  strategy_retrieval?: StrategyRetrieval;
  reasoning_plan?: ReasoningPlan;
  generated_code?: GeneratedCode;
  validation_result?: ValidationResult;
  iteration_history: IterationRecord[];
  elapsed_seconds?: number;
  passed?: boolean;
  total_iterations?: number;
}

export interface PipelineStage {
  id: string;
  label: string;
  shortLabel: string;
  status: StageStatus;
}

export interface DemoInfo {
  id: string;
  title: string;
  category: string;
  difficulty: string;
  expected_algorithm: string;
  description: string;
}
