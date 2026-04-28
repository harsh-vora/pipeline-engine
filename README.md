# pipeline-engine

![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-experimental-orange)
![Architecture](https://img.shields.io/badge/architecture-monorepo%20pipeline-informational)

**Production-grade async pipeline for reliable, decision-ready systems**

---

## 🚀 Why this exists

Most engineering teams spend their time tuning business logic.

Far fewer spend equal effort on the system around that logic:

- how work is claimed
- how retries behave
- how state is persisted
- how failures become visible
- how distributed execution avoids duplication

`pipeline-engine` exists to make those concerns first-class.

> The point is not just to get an answer.  
> The point is to get an answer that is **repeatable, observable, and operationally trustworthy**.

---

## 🧠 What this demonstrates

This repository is not an application product.

It is a **public systems-layer extraction**, showing how to build:

- deterministic background pipelines
- explicit job lifecycle management
- file-locked local persistence
- optional Redis-backed coordination
- streaming visibility into execution state
- pluggable scoring, evaluation, and feedback loops
- clean separation between infrastructure and execution logic

---

## 🏗 Architecture

```mermaid
flowchart LR
    Client["Client"] --> API["API Service<br/>services/api"]
    API --> Queue["Queue + Claims<br/>core/queue.py<br/>core/redis_claim.py"]
    Queue --> Worker["Worker<br/>core/worker.py"]
    Worker --> Exec["Execution Service<br/>services/ml"]
    Worker --> FSM["Job State FSM<br/>core/job_state.py"]
    Worker --> Store["Persistence<br/>core/persistence.py"]
    FSM --> Events["SSE Stream<br/>core/events.py"]
    Exec --> Feedback["Feedback + Lifecycle<br/>services/ml/app/feedback<br/>services/ml/app/lifecycle"]
    Exec --> Eval["Optimization + Evaluation<br/>services/ml/app/optimization"]
    API --> Contracts["Shared Schemas<br/>packages/schemas"]
    Exec --> Contracts
```

---

## ⚙️ Core Components

| Module | Description |
|------|-------------|
| `core/worker.py` | Async worker loop with retries and bounded failure handling |
| `core/queue.py` | Local JSON queue plus optional Redis queue |
| `core/job_state.py` | Explicit finite-state lifecycle for jobs |
| `core/persistence.py` | File-locked JSON persistence for durable local state |
| `core/events.py` | SSE-friendly event publication and replay |
| `core/redis_claim.py` | Redis `SET NX` coordination for distributed claiming |
| `services/api` | FastAPI control plane for job submission and status streaming |
| `services/ml` | Generic execution and feedback service layer |
| `packages/schemas` | Shared Python and TypeScript contracts |

---

## 🗂 Workspace Layout

```text
.
├── core/
│   ├── worker.py
│   ├── queue.py
│   ├── job_state.py
│   ├── persistence.py
│   ├── redis_claim.py
│   ├── scoring.py
│   ├── learning_loop.py
│   ├── optimization.py
│   └── events.py
├── services/
│   ├── api/
│   │   └── app/
│   └── ml/
│       └── app/
├── packages/
│   └── schemas/
├── infra/
│   └── local/
└── tests/
```

---

## 🔧 Design Principles

### Deterministic Execution
Given the same input and configuration, the system should behave the same way every time.

### Idempotent Recovery
Retries are expected, not exceptional. They should be safe by default.

### Explicit State
The lifecycle of a job should never be inferred from side effects alone.

### Infrastructure First
Queueing, claiming, persistence, and visibility are treated as product-critical concerns.

### Operational Clarity
If something fails, the system should explain where, when, and in what state.

---

## ⚡ Quick Start

```bash
git clone https://github.com/harsh-vora/pipeline_engine.git
cd pipeline_engine
npm run infra:up
npm run dev:api
```

In another terminal:

```bash
npm run dev:ml
```

Optional worker loop:

```bash
npm run dev:worker
```

Run tests:

```bash
python3 -B -m unittest discover -s tests -v
```

---

## 🧩 Plug in your own system

```python
class MyScoringEngine:
    def score(self, signals, context=None):
        if not signals:
            return {"score": 0.0}
        return {"score": sum(signals.values()) / len(signals)}
```

The public repo intentionally keeps the scoring layer generic.  
Execution logic can be swapped without changing the worker, queue, persistence, or API surfaces.

---

## 📊 Example Use Cases

- ML inference pipelines
- batch evaluation systems
- asynchronous scoring workflows
- experiment runners
- feedback-driven model operations
- reliability-first internal platforms

---

## 🧠 Design Decisions

This system is built around a few deliberate tradeoffs. The goal is not maximum flexibility, but **consistency under real-world conditions**.

---

### 1. Monorepo layout over a single-package demo

The repository keeps separate API, execution, and schema workspaces.

**Why:**
- mirrors how real systems evolve
- keeps boundaries visible
- makes shared contracts explicit

**Tradeoff:**
- slightly more structure than a minimal example

---

### 2. Dual queue strategy (JSON + Redis)

The system supports:
- local JSON queue for development
- Redis queue for distributed coordination

**Why:**
- same execution model across small and larger deployments
- local development stays simple
- distributed mode stays optional

---

### 3. Explicit job lifecycle (FSM)

Each job moves through defined states:
`queued → running → completed / failed`

**Why:**
- removes ambiguous status handling
- improves recovery behavior
- makes status streaming reliable

---

### 4. Persistence-first execution

State is written deliberately instead of being reconstructed from logs or side effects.

**Why:**
- restarts are easier to reason about
- history can be replayed
- local durability does not require external infrastructure

---

### 5. Distributed claiming via Redis

Redis is used only for a narrow, understandable primitive: claim once, work once.

**Why:**
- small operational surface area
- easy to inspect and debug
- enough coordination for many worker topologies

---

### 6. Service boundaries over implicit imports

The API service submits and observes work.  
The execution service performs work.  
Shared contracts live in their own package.

**Why:**
- clearer ownership
- less accidental coupling
- easier future replacement of internal implementations

---

### 7. Feedback and lifecycle helpers as separate modules

Feedback ingestion, drift detection, lifecycle phase tracking, and candidate evaluation are separate concerns.

**Why:**
- avoids one oversized pipeline module
- keeps operational reasoning local to each concern
- makes testing simpler and more targeted

---

## ⚠️ Failure Modes & Guarantees

This system is designed with failure as a default condition.

### What can fail
- worker interruption during execution
- duplicate processing attempts
- partial progress without final completion
- queue drift between local and distributed modes
- execution-service unavailability

### How the system handles it

**Idempotent execution bias**  
Jobs are structured so retrying them is a normal recovery path.

**Explicit lifecycle tracking**  
State transitions are recorded rather than guessed.

**Durable persistence**  
Job and event history are stored in a file-locked local state file.

**Bounded retries**  
Failures either recover deterministically or terminate clearly.

**Observable event flow**  
Consumers can subscribe to state changes over SSE.

---

### Guarantees

- Jobs are not silently discarded
- Job status is explicit and visible
- Failures surface in persisted state and streamed events
- Local development and distributed coordination share the same mental model

---

In practice:

> reliability is not treated as an edge case.  
> it is the organizing constraint of the system.

---

## 📌 Summary

The system prioritizes:

- **reliability over cleverness**
- **clarity over abstraction**
- **consistency over flexibility**

Because in production systems:
> failures are not edge cases, they are the default.

---

## 📜 License

MIT
