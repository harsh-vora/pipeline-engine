export type JobStatus = "queued" | "running" | "completed" | "failed";

export interface JobCreateRequest {
  job_type: "score" | "evaluate" | "noop";
  payload: Record<string, unknown>;
  max_attempts?: number | null;
}

export interface JobCreateResponse {
  job_id: string;
  status: JobStatus;
}

export interface JobResponse {
  job_id: string;
  status: JobStatus;
  result: Record<string, unknown> | null;
  error: string | null;
}

export interface JobEvent {
  sequence: number;
  job_id: string;
  status: JobStatus;
  message: string;
  timestamp: string;
  attempt: number;
  result: Record<string, unknown> | null;
  error: string | null;
}

export interface FeedbackObservation {
  subject_id: string;
  item_id: string;
  source: string;
  metrics: Record<string, number>;
  window: string;
  predicted: Record<string, number>;
  timestamp: string;
}
