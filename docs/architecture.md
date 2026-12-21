# Architecture
```mermaid
flowchart LR
 G[Generator] --> R[Raw CSV]
 S[Live simulator] --> R
 R --> C[Validate and clean] --> D[(SQLite)]
 C --> A[Exclusion audit]
 D --> Q[SQL, RFM, basket] --> P[Reports]
 D --> U[Streamlit and assistant]
 C --> B[CSV for Power BI and PostgreSQL]
```
SQLite keeps setup simple. The live simulator reloads all tables per event: fine for a demo, not for high volume. No Kafka or Spark is needed at this size. The LLM only selects an approved query.
