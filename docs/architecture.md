# Architecture & Data Flow

```mermaid
flowchart TD
    subgraph Input ["Netlist & Specs"]
        A1[Circuit Netlist (.cir)]
        A2[Specification JSON (spec.json)]
    end

    subgraph Execution ["Execution Engine"]
        B[NgspiceRunner (-b batch mode)]
    end

    subgraph Parsing ["Parsing & Analysis"]
        C1[NgspiceParser (wrdata / stdout)]
        C2[SpecVerifier (Pass/Fail Evaluation)]
    end

    subgraph Output ["Outputs & Artifacts"]
        D1[JSON / CSV Reports]
        D2[Publication-Grade Plots (Bode, Transient, DC)]
    end

    A1 --> B
    A2 --> C2
    B -->|Stdout & Artifacts| C1
    C1 --> C2
    C1 --> D2
    C2 --> D1
```
