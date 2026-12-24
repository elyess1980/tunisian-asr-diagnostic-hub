# تصنيف المفاهيم الـ160

## A. LLM
BUILD: ردود ثابتة ومنظمة. SKIP: لا حاجة لتدريب أو وسائط.

- **BUILD (5):** Temperature and Top-p، System Prompts، Few-shot Prompting، Structured Outputs، Hallucinations
- **LEARN (9):** Tokenization، Transformer Architecture، Self-Attention، Context Windows، KV Cache، Chain of Thought، Reasoning Models، Token Pricing، Open vs Closed Models
- **SKIP (6):** Prompt Caching، Multimodal Inputs، Fine-tuning with LoRA، QLoRA، Quantization، Distillation

## B. RAG
SKIP: لا توجد وثائق نبحث فيها.

- **SKIP (20):** Embeddings، Cosine Similarity، Chunking Strategies، Vector Databases، pgvector، HNSW Indexes، Metadata Filtering، BM25 Keyword Search، Hybrid Search، Reranking، Query Rewriting، HyDE، Contextual Retrieval، Parent-Child Chunking، Document Parsing، Citations، GraphRAG، Agentic RAG، Recall@k، MRR and nDCG

## C. AI Agents
SKIP: الوكلاء يعملون بالترتيب دون أدوات أو استقلالية.

- **BUILD (4):** State and Checkpoints، Human in the Loop، Context Engineering، Stop Conditions
- **LEARN (1):** The Agent Loop
- **SKIP (15):** Tool Calling، ReAct Pattern، Planning، Reflection، Short-term Memory، Long-term Memory، MCP Servers، MCP Clients، Agent Skills، Multi-agent Handoffs، Orchestrator-Worker Pattern، LangGraph، OpenAI Agents SDK، Context Compaction، A2A Protocol

## D. AI System Design
BUILD: حدود Groq والميزانية. SKIP: لا يناسب الحجم.

- **BUILD (4):** Model Fallbacks، Token Budgets، Provider Rate Limits، Cost Optimization
- **LEARN (3):** Throughput vs Latency، GPU vs API Cost، RAG vs Fine-tuning
- **SKIP (13):** Model Routing، Semantic Caching، Prefix Caching، Streaming Responses، Time to First Token، Inference Serving with vLLM، Continuous Batching، PagedAttention، Speculative Decoding، Batch Inference، Async Job Pipelines، Multi-tenant Design، Context Window Management

## E. Backend
BUILD: الاتصال بـ Groq. SKIP: لا server ولا حسابات.

- **BUILD (6):** HTTP and Status Codes، Rate Limiting، Idempotency Keys، Retries with Backoff، Input Validation with Pydantic، Logging and Monitoring
- **LATER (2):** REST APIs، Async and Await
- **LEARN (1):** SQL vs NoSQL
- **SKIP (11):** Streaming with SSE، WebSockets، Authentication with JWT، OAuth 2.0، Database Indexing، Transactions and ACID، Caching with Redis، Message Queues، Background Jobs، File Uploads to S3، Pagination

## F. Evals
BUILD: قياس الجودة. LATER: عند مقارنة نسخ.

- **BUILD (9):** Golden Datasets، Error Analysis، Rubric Scoring، Faithfulness، Regression Evals in CI، Human Labeling، Synthetic Test Data، P95 Latency، Cost per Request
- **LATER (6):** LLM as a Judge، Pairwise Comparison، A/B Testing Prompts، Tracing، Langfuse، User Feedback Loops
- **SKIP (5):** Answer Relevance، Context Precision، Tool Call Accuracy، Trajectory Evals، OpenTelemetry for LLMs

## G. AI Security
BUILD: حماية المفتاح والبيانات. SKIP: لا أدوات ولا RAG.

- **BUILD (9):** Prompt Injection، Indirect Prompt Injection، Input Guardrails، Output Validation، PII Redaction، Data Leakage، Secrets Management، Human Approval for Actions، Audit Logging
- **LATER (1):** Red Teaming
- **LEARN (3):** Jailbreaks، OWASP Top 10 for LLMs، API Key Rotation
- **SKIP (7):** Least-privilege Tools، Tool Sandboxing، Authorization for Agents، Content Moderation، Data Poisoning، Access Control in RAG، MCP Server Trust

## H. Deployment
BUILD: CI والإصدارات. SKIP: لا server.

- **BUILD (8):** CI/CD Pipelines، GitHub Actions، Eval Gates in CI، Environment Configs، Alerts and Dashboards، Prompt Versioning، Model Versioning، Rollbacks
- **LATER (1):** Docker
- **SKIP (11):** Docker Compose، Kubernetes Basics، Infrastructure as Code، Serverless Functions، GPU Instances، Ollama for Local Models، Autoscaling، Load Balancing، Canary Releases، Feature Flags، Health Checks

## المجموع
BUILD=45, LEARN=17, SKIP=88, LATER=10 = 160

## محفزات LATER
- REST APIs, Async: طلب واجهة ويب أو بطء مقاس
- Judge, Pairwise, A/B: مقارنة نسختين من prompt
- Tracing, Langfuse: السجلات لا تكفي
- User Feedback: مستعملون آخرون
- Red Teaming: قبل استعمال تجاري
- Docker: تعذر التثبيت على جهاز آخر
