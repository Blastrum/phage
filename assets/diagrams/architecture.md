# Architecture Diagrams

## TwoPass Core

```mermaid
graph TB
    subgraph TwoPass Core
        P1[Phase 1: Brainstorm]
        P2[Phase 2: Acceptance Criteria]
        P3[Phase 3: Plan + Audit 1]
        P4[Phase 4: Execute]
        P5[Phase 5: Final Audit 2]
        P6[Phase 6: Lessons]
    end

    subgraph Safety Gates
        SG[6 Immutable Gates]
    end

    subgraph Adapter
        W[Worker AI]
    end

    subgraph Reviewer
        R[Reviewer AI]
    end

    P1 --> P2 --> P3
    P3 --> R
    R -->|go/block| P4
    P4 --> P5
    P5 --> R
    R -->|go/block| P6

    SG -.->|fires on every phase| P1
    SG -.->|fires on every phase| P4

    W --> P1
    W --> P4
```

## Twin Run Benchmark

```mermaid
graph LR
    subgraph "Frozen Lane (A)"
        FA[Task 1] --> FB[Task 2] --> FC[...] --> FZ[Task 6]
    end

    subgraph "Learning Lane (B)"
        LA[Task 1] --> LB[Task 2] --> LC[...] --> LZ[Task 6]
        LB -.->|reads lessons from| LA
        LC -.->|reads lessons from| LB
    end

    FA --> LA
    FB --> LB
    FC --> LC
    FZ --> LZ

    style FA fill:#f88
    style FB fill:#f88
    style FC fill:#f88
    style FZ fill:#f88
    style LA fill:#8f8
    style LB fill:#8f8
    style LC fill:#8f8
    style LZ fill:#8f8
```
