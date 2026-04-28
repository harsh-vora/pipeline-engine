from pathlib import Path


OUTPUT = """export type JobStatus = "queued" | "running" | "completed" | "failed";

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
"""


def main() -> None:
    target = Path(__file__).resolve().parent / "typescript" / "src" / "generated.ts"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(OUTPUT, encoding="utf-8")


if __name__ == "__main__":
    main()
