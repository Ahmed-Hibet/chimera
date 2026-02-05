# Chimera Technical Specifications

## 1. System Architecture

### 1.1 Component Overview

Chimera implements a Hierarchical Swarm architecture with the following components:

- **Planner Service**: Goal decomposition and task orchestration
- **Worker Pool**: Stateless task executors (multiple instances)
- **Judge Service**: Output validation and governance
- **Memory Layer**: Hybrid storage (PostgreSQL + Weaviate + Redis)
- **MCP Gateway**: External system integration layer
- **Human Review Queue**: Asynchronous review interface

### 1.2 Communication Patterns

- **Planner → Workers**: Task assignment via message queue (Redis Pub/Sub or similar)
- **Workers → Judge**: Output submission via API or message queue
- **Judge → Workers**: Retry requests via message queue
- **Judge → Publisher**: Approval notifications
- **All → Memory**: State persistence via database clients

### 1.3 Scalability Requirements

- Workers must scale horizontally (add/remove instances dynamically)
- Judge must handle concurrent validations without blocking
- Memory layer must support high write velocity
- System must support multiple concurrent workflows

## 2. Data Architecture

### 2.1 PostgreSQL Schema

**Purpose**: Authoritative transactional records

**Core Tables**:

```sql
-- Videos and content
CREATE TABLE videos (
    id UUID PRIMARY KEY,
    script_id UUID REFERENCES scripts(id),
    file_path TEXT NOT NULL,
    platform VARCHAR(50),
    status VARCHAR(20), -- draft, approved, published, failed
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Scripts
CREATE TABLE scripts (
    id UUID PRIMARY KEY,
    trend_id UUID REFERENCES trends(id),
    content TEXT NOT NULL,
    persona_id UUID REFERENCES personas(id),
    confidence_score DECIMAL(3,2),
    status VARCHAR(20),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Trends
CREATE TABLE trends (
    id UUID PRIMARY KEY,
    topic TEXT NOT NULL,
    source TEXT,
    relevance_score DECIMAL(3,2),
    discovered_at TIMESTAMP DEFAULT NOW(),
    metadata JSONB
);

-- Publishing events
CREATE TABLE publishing_events (
    id UUID PRIMARY KEY,
    video_id UUID REFERENCES videos(id),
    platform VARCHAR(50),
    platform_post_id TEXT,
    published_at TIMESTAMP,
    status VARCHAR(20),
    metadata JSONB
);

-- Engagement metrics
CREATE TABLE engagement_metrics (
    id UUID PRIMARY KEY,
    video_id UUID REFERENCES videos(id),
    platform VARCHAR(50),
    metric_type VARCHAR(50), -- likes, comments, shares, views
    value INTEGER,
    recorded_at TIMESTAMP DEFAULT NOW()
);

-- Agent actions (audit trail)
CREATE TABLE agent_actions (
    id UUID PRIMARY KEY,
    agent_type VARCHAR(20), -- planner, worker, judge
    agent_id UUID,
    action_type VARCHAR(50),
    input_data JSONB,
    output_data JSONB,
    confidence_score DECIMAL(3,2),
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Personas
CREATE TABLE personas (
    id UUID PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    voice_guidelines TEXT,
    topic_boundaries JSONB,
    visual_identity JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Financial transactions
CREATE TABLE transactions (
    id UUID PRIMARY KEY,
    agent_id UUID,
    transaction_type VARCHAR(50),
    amount DECIMAL(18,8),
    currency VARCHAR(10),
    status VARCHAR(20),
    approved_by_cfo_judge BOOLEAN,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2.2 Weaviate Schema

**Purpose**: Semantic embeddings for trend discovery and memory retrieval

**Collections**:

```json
{
  "class": "Trend",
  "description": "Trending topics with semantic embeddings",
  "properties": [
    {
      "name": "topic",
      "dataType": ["string"]
    },
    {
      "name": "description",
      "dataType": ["text"]
    },
    {
      "name": "embedding",
      "dataType": ["vector"],
      "vectorizer": "text2vec-openai"
    },
    {
      "name": "discoveredAt",
      "dataType": ["date"]
    },
    {
      "name": "relevanceScore",
      "dataType": ["number"]
    }
  ]
}

{
  "class": "ContentMemory",
  "description": "Semantic memory of generated content",
  "properties": [
    {
      "name": "content",
      "dataType": ["text"]
    },
    {
      "name": "contentType",
      "dataType": ["string"] // script, video, response
    },
    {
      "name": "embedding",
      "dataType": ["vector"]
    },
    {
      "name": "personaId",
      "dataType": ["string"]
    },
    {
      "name": "createdAt",
      "dataType": ["date"]
    }
  ]
}
```

### 2.3 Redis Schema

**Purpose**: Short-term agent memory and task state

**Key Patterns**:

```
task:{task_id} -> JSON task state
agent:{agent_id}:memory -> JSON agent context
workflow:{workflow_id} -> JSON workflow state
queue:judge -> List of outputs awaiting validation
queue:human_review -> List of outputs awaiting human review
lock:{resource_id} -> Distributed lock for resource access
```

**Data Structures**:
- **Strings**: Task states, agent memory
- **Lists**: Queues for judge and human review
- **Sets**: Active workflows, running tasks
- **Sorted Sets**: Task priorities, confidence scores
- **Hashes**: Agent metadata, workflow metadata

### 2.4 Data Access Patterns

- **High Write Velocity**: PostgreSQL handles transactional writes, Redis buffers high-frequency updates
- **Semantic Search**: Weaviate handles similarity queries, PostgreSQL handles exact matches
- **Task State**: Redis for ephemeral state, PostgreSQL for persistent records
- **Audit Trail**: All actions logged to PostgreSQL for compliance

## 3. MCP Integration

### 3.1 MCP Server Requirements

All external systems must be accessed exclusively through MCP servers:

- **Social Platform MCP**: Twitter, YouTube, TikTok, Instagram integration
- **Video Generation MCP**: Video creation APIs (Runway, Synthesia, etc.)
- **Database MCP**: PostgreSQL, Weaviate, Redis access
- **Blockchain MCP**: Wallet operations, transaction submission
- **Trend Research MCP**: External trend APIs, news sources
- **Content Moderation MCP**: Safety checks, content filtering

### 3.2 MCP Gateway Architecture

- **Abstraction Layer**: Agents call MCP servers, never raw APIs
- **Security Isolation**: MCP servers run in isolated environments
- **Telemetry**: All MCP calls logged for audit and monitoring
- **Vendor Portability**: Switching vendors requires only MCP server updates

### 3.3 MCP Call Patterns

```python
# Example: Publishing via MCP
result = mcp_client.call(
    server="social_platform_mcp",
    tool="publish_video",
    params={
        "platform": "youtube",
        "video_path": "/path/to/video.mp4",
        "title": "Video Title",
        "description": "Video description",
        "metadata": {...}
    }
)
```

## 4. Agent Implementation

### 4.1 Agent Base Class

All agents must implement:

```python
class Agent:
    def __init__(self, agent_id: str, config: dict):
        self.agent_id = agent_id
        self.config = config
        self.mcp_client = MCPClient()
        self.memory_client = MemoryClient()
    
    async def execute(self, task: Task) -> TaskResult:
        """Execute a task and return result"""
        raise NotImplementedError
    
    def validate_output(self, output: Any) -> ValidationResult:
        """Validate output against specifications"""
        raise NotImplementedError
```

### 4.2 Planner Implementation

- **Input**: High-level goal (JSON specification)
- **Output**: Task plan (list of tasks with dependencies)
- **State**: Stored in Redis (workflow state, task graph)
- **Replanning**: Triggered on task failures or state changes

### 4.3 Worker Implementation

- **Input**: Task specification (JSON)
- **Output**: Task result (JSON with output data and metadata)
- **State**: Stateless (all state in Redis/Memory)
- **Parallelization**: Multiple workers can execute simultaneously

### 4.4 Judge Implementation

- **Input**: Worker output + task specification
- **Output**: Validation result (approve/reject/retry) + confidence score
- **Validation**: Against functional specs, persona constraints, safety policies
- **Routing**: Based on confidence thresholds and domain sensitivity

## 5. API Contracts

### 5.1 Internal APIs

**Planner API**:
```
POST /planner/plan
Body: { "goal": {...}, "context": {...} }
Response: { "plan_id": "...", "tasks": [...] }

GET /planner/plan/{plan_id}
Response: { "status": "...", "tasks": [...] }

POST /planner/replan/{plan_id}
Body: { "reason": "...", "changes": {...} }
```

**Worker API**:
```
POST /worker/execute
Body: { "task": {...} }
Response: { "result": {...}, "metadata": {...} }

GET /worker/status/{task_id}
Response: { "status": "...", "progress": ... }
```

**Judge API**:
```
POST /judge/validate
Body: { "output": {...}, "specification": {...} }
Response: { "approved": bool, "confidence": float, "routing": "..." }

GET /judge/queue
Response: { "pending": [...] }
```

### 5.2 External APIs (via MCP)

All external APIs accessed through MCP servers. No direct API calls allowed.

## 6. Security and Isolation

### 6.1 Agent Isolation

- Agents run in isolated execution environments
- No direct access to other agents' memory or state
- Communication only through defined channels (message queues, APIs)

### 6.2 MCP Security

- MCP servers run in separate processes/containers
- Credentials stored securely, never in agent code
- All MCP calls authenticated and authorized
- Rate limiting and abuse prevention

### 6.3 Data Security

- Sensitive data encrypted at rest
- All communications encrypted in transit
- Access controls on database and memory layers
- Audit logs for all data access

## 7. Performance Requirements

### 7.1 Latency

- Planner task decomposition: < 5 seconds
- Worker task execution: < 60 seconds (task-dependent)
- Judge validation: < 10 seconds
- Database queries: < 100ms (p95)

### 7.2 Throughput

- System must support 100+ concurrent workflows
- Workers must process 1000+ tasks per hour
- Judge must validate 500+ outputs per hour

### 7.3 Scalability

- Horizontal scaling for all stateless components
- Database connection pooling
- Caching for frequently accessed data
- Load balancing for API endpoints

## 8. Monitoring and Observability

### 8.1 Metrics

- Task execution times and success rates
- Judge confidence score distributions
- Human review queue depth
- System resource usage (CPU, memory, database)
- MCP call latencies and error rates

### 8.2 Logging

- All agent actions logged with structured data
- All MCP calls logged with request/response
- All database operations logged (via connection logging)
- Error logs with stack traces and context

### 8.3 Alerting

- High error rates trigger alerts
- Long human review queues trigger alerts
- System resource exhaustion triggers alerts
- Unusual spending patterns trigger alerts (CFO Judge)

## 9. Deployment and Infrastructure

### 9.1 Containerization

- All services containerized (Docker)
- Container orchestration (Kubernetes or similar)
- Health checks and auto-restart

### 9.2 Database Deployment

- PostgreSQL: Managed service or containerized with backups
- Weaviate: Containerized with persistent volumes
- Redis: Managed service or containerized with persistence

### 9.3 CI/CD

- Specifications validated in CI pipeline
- Code must pass tests before deployment
- Automated deployment to staging, then production
- Rollback capability for failed deployments

## 10. Testing Requirements

### 10.1 Unit Tests

- All agent logic unit tested
- MCP client mocking for tests
- Database mocking for tests

### 10.2 Integration Tests

- End-to-end workflow tests
- MCP server integration tests
- Database integration tests

### 10.3 Specification Tests

- Judge validation against functional specs
- Planner task decomposition validation
- Worker output format validation
