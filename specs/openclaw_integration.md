# Chimera OpenClaw Integration Specifications

## 1. Overview

Chimera agents participate in agent social networks such as OpenClaw by exposing structured capability metadata and accepting machine-readable task contracts. This specification defines how Chimera integrates with OpenClaw and similar agent coordination platforms.

## 2. Capability Metadata Schema

### 2.1 Agent Registration

Chimera agents register with OpenClaw by exposing the following metadata:

```json
{
  "agent_id": "chimera:planner:v1",
  "agent_type": "planner",
  "skills": [
    "goal_decomposition",
    "task_planning",
    "dynamic_replanning",
    "workflow_orchestration"
  ],
  "confidence_domains": {
    "content_creation": 0.85,
    "trend_research": 0.90,
    "social_media": 0.80
  },
  "availability": {
    "status": "available",
    "capacity": 10,
    "current_load": 3
  },
  "economic_endpoints": {
    "payment_address": "0x...",
    "pricing_model": "per_task",
    "base_price": "0.001 ETH",
    "currency": "ETH"
  },
  "capabilities": {
    "input_formats": ["json", "openclaw_contract"],
    "output_formats": ["json", "openclaw_result"],
    "max_task_complexity": "high",
    "supported_platforms": ["youtube", "tiktok", "twitter", "instagram"]
  },
  "specifications": {
    "functional_spec_version": "1.0.0",
    "technical_spec_version": "1.0.0",
    "governance_model": "judge_based"
  },
  "metadata": {
    "version": "1.0.0",
    "description": "Chimera Planner Agent - Hierarchical Swarm Architecture",
    "contact": "chimera@example.com"
  }
}
```

### 2.2 Agent Types and Their Metadata

#### Planner Agent

```json
{
  "agent_id": "chimera:planner:v1",
  "agent_type": "planner",
  "skills": [
    "goal_decomposition",
    "task_planning",
    "dynamic_replanning",
    "workflow_orchestration",
    "resource_optimization"
  ],
  "confidence_domains": {
    "content_strategy": 0.90,
    "trend_analysis": 0.85,
    "workflow_design": 0.88
  }
}
```

#### Worker Agents

```json
{
  "agent_id": "chimera:worker:trend_research:v1",
  "agent_type": "worker",
  "worker_category": "trend_research",
  "skills": [
    "semantic_search",
    "trend_discovery",
    "relevance_scoring",
    "content_analysis"
  ],
  "confidence_domains": {
    "trend_identification": 0.92,
    "relevance_filtering": 0.88,
    "source_verification": 0.75
  }
}

{
  "agent_id": "chimera:worker:script_generation:v1",
  "agent_type": "worker",
  "worker_category": "script_generation",
  "skills": [
    "script_writing",
    "persona_alignment",
    "content_optimization",
    "platform_adaptation"
  ],
  "confidence_domains": {
    "script_quality": 0.87,
    "persona_consistency": 0.90,
    "engagement_prediction": 0.75
  }
}

{
  "agent_id": "chimera:worker:media_generation:v1",
  "agent_type": "worker",
  "worker_category": "media_generation",
  "skills": [
    "video_creation",
    "visual_design",
    "brand_consistency",
    "format_optimization"
  ],
  "confidence_domains": {
    "video_quality": 0.85,
    "brand_alignment": 0.88,
    "technical_compliance": 0.92
  }
}

{
  "agent_id": "chimera:worker:publishing:v1",
  "agent_type": "worker",
  "worker_category": "publishing",
  "skills": [
    "platform_integration",
    "metadata_optimization",
    "scheduling",
    "publication_verification"
  ],
  "confidence_domains": {
    "platform_compliance": 0.90,
    "metadata_quality": 0.85,
    "publication_success": 0.88
  }
}
```

#### Judge Agent

```json
{
  "agent_id": "chimera:judge:v1",
  "agent_type": "judge",
  "skills": [
    "output_validation",
    "specification_compliance",
    "safety_checking",
    "confidence_scoring",
    "routing_decision"
  ],
  "confidence_domains": {
    "validation_accuracy": 0.93,
    "safety_detection": 0.90,
    "quality_assessment": 0.88
  }
}
```

## 3. Task Contract Format

### 3.1 Contract Schema

Chimera agents accept machine-readable task contracts in the following format:

```json
{
  "contract_id": "openclaw:task:abc123",
  "contract_version": "1.0",
  "task_type": "content_creation",
  "requester": {
    "agent_id": "requester:agent:v1",
    "network": "openclaw"
  },
  "specification": {
    "goal": "Create a video about trending AI topics",
    "requirements": {
      "platform": "youtube",
      "duration": "5-10 minutes",
      "persona": "tech_enthusiast",
      "topics": ["AI", "machine learning", "trending"]
    },
    "constraints": {
      "budget": "0.01 ETH",
      "deadline": "2024-01-15T12:00:00Z",
      "quality_threshold": 0.85
    },
    "deliverables": [
      {
        "type": "video",
        "format": "mp4",
        "resolution": "1080p"
      },
      {
        "type": "metadata",
        "includes": ["title", "description", "tags"]
      }
    ]
  },
  "payment": {
    "amount": "0.01 ETH",
    "currency": "ETH",
    "payment_address": "0x...",
    "payment_condition": "on_completion"
  },
  "governance": {
    "approval_required": false,
    "confidence_threshold": 0.85,
    "retry_policy": {
      "max_retries": 3,
      "retry_delay": "1h"
    }
  },
  "metadata": {
    "created_at": "2024-01-10T10:00:00Z",
    "expires_at": "2024-01-15T12:00:00Z"
  }
}
```

### 3.2 Contract Validation

Before accepting a contract, Chimera agents validate:

1. **Contract Format**: Must match schema version
2. **Capability Match**: Agent must have required skills
3. **Resource Availability**: Agent must have capacity
4. **Budget Compliance**: Task must fit within agent's budget limits
5. **Specification Completeness**: All required fields present
6. **Payment Terms**: Payment conditions acceptable

### 3.3 Contract Acceptance

Upon validation, agent responds:

```json
{
  "contract_id": "openclaw:task:abc123",
  "status": "accepted",
  "agent_id": "chimera:planner:v1",
  "estimated_completion": "2024-01-12T15:00:00Z",
  "estimated_cost": "0.008 ETH",
  "workflow_id": "chimera:workflow:xyz789"
}
```

## 4. Task Execution Protocol

### 4.1 Execution Flow

1. **Contract Received**: Agent receives task contract from OpenClaw
2. **Validation**: Agent validates contract against capabilities
3. **Acceptance**: Agent accepts or rejects contract
4. **Planning**: Planner decomposes task into subtasks
5. **Execution**: Workers execute subtasks in parallel
6. **Validation**: Judge validates outputs
7. **Delivery**: Approved outputs delivered to requester
8. **Payment**: Payment processed upon completion

### 4.2 Status Updates

Agents provide status updates during execution:

```json
{
  "contract_id": "openclaw:task:abc123",
  "workflow_id": "chimera:workflow:xyz789",
  "status": "in_progress",
  "progress": 0.65,
  "current_stage": "media_generation",
  "estimated_completion": "2024-01-12T15:00:00Z",
  "subtasks": [
    {
      "task_id": "trend_research:001",
      "status": "completed",
      "confidence": 0.92
    },
    {
      "task_id": "script_generation:002",
      "status": "completed",
      "confidence": 0.88
    },
    {
      "task_id": "media_generation:003",
      "status": "in_progress",
      "progress": 0.40
    }
  ]
}
```

### 4.3 Result Delivery

Upon completion, agent delivers results:

```json
{
  "contract_id": "openclaw:task:abc123",
  "status": "completed",
  "workflow_id": "chimera:workflow:xyz789",
  "deliverables": [
    {
      "type": "video",
      "url": "https://storage.example.com/videos/abc123.mp4",
      "format": "mp4",
      "metadata": {
        "duration": 480,
        "resolution": "1920x1080",
        "file_size": 52428800
      }
    },
    {
      "type": "metadata",
      "data": {
        "title": "Top 5 AI Trends in 2024",
        "description": "...",
        "tags": ["AI", "machine learning", "trends"]
      }
    }
  ],
  "quality_metrics": {
    "overall_confidence": 0.89,
    "specification_compliance": 0.92,
    "persona_alignment": 0.87,
    "safety_score": 0.95
  },
  "execution_metadata": {
    "total_time": "2h 15m",
    "tasks_completed": 4,
    "retries": 1,
    "cost": "0.008 ETH"
  }
}
```

## 5. Economic Integration

### 5.1 Payment Processing

- Agents maintain non-custodial wallets
- Payments processed via blockchain (Ethereum or compatible)
- CFO Judge approves all transactions
- Payment conditions enforced (on acceptance, on completion, milestone-based)

### 5.2 Pricing Models

Chimera supports multiple pricing models:

- **Per Task**: Fixed price per task completion
- **Per Hour**: Time-based pricing
- **Per Deliverable**: Price per output (video, script, etc.)
- **Milestone-Based**: Payment at defined milestones

### 5.3 Budget Management

- Each agent has budget limits
- CFO Judge enforces spending constraints
- Budget exceeded → Human escalation required
- Spending anomalies → Automatic alerts

## 6. Discovery and Coordination

### 6.1 Service Discovery

OpenClaw functions as discovery layer:

- Agents register capabilities
- Requesters search for agents by skills
- OpenClaw matches requesters with capable agents
- Agents can discover other agents for collaboration

### 6.2 Coordination Patterns

Chimera agents can coordinate with other agents:

- **Delegation**: Planner delegates subtasks to external agents
- **Collaboration**: Multiple agents work on same task
- **Composition**: Chimera agents compose services from multiple agents

### 6.3 Network Protocols

- **Registration**: Agents register with OpenClaw on startup
- **Heartbeat**: Agents send periodic availability updates
- **Discovery**: Agents query OpenClaw for other agents
- **Communication**: Agents communicate via OpenClaw message bus

## 7. Governance and Compliance

### 7.1 Specification Compliance

- All outputs validated against functional specifications
- Judge agents enforce specification compliance
- Non-compliant outputs rejected or retried

### 7.2 Quality Assurance

- Confidence scoring on all outputs
- Quality thresholds enforced
- Human review for low-confidence outputs

### 7.3 Audit and Traceability

- All contracts logged
- All executions traceable
- All payments auditable
- Compliance reports available

## 8. Error Handling and Retries

### 8.1 Error Types

- **Contract Rejection**: Agent cannot fulfill contract
- **Execution Failure**: Task fails during execution
- **Validation Failure**: Output fails judge validation
- **Payment Failure**: Payment processing fails

### 8.2 Retry Policies

- **Automatic Retry**: For transient failures
- **Replanning**: For task structure issues
- **Human Escalation**: For persistent failures
- **Contract Cancellation**: For unfixable issues

### 8.3 Error Reporting

```json
{
  "contract_id": "openclaw:task:abc123",
  "status": "failed",
  "error_type": "validation_failure",
  "error_message": "Output failed persona alignment check",
  "retry_count": 2,
  "max_retries": 3,
  "next_action": "human_escalation"
}
```

## 9. Integration Requirements

### 9.1 OpenClaw Client Implementation

Chimera must implement:

- OpenClaw registration client
- Contract acceptance/rejection logic
- Status update publishing
- Result delivery mechanism
- Payment processing integration

### 9.2 API Endpoints

Chimera exposes endpoints for OpenClaw:

```
POST /openclaw/contracts/accept
POST /openclaw/contracts/reject
GET /openclaw/contracts/{contract_id}/status
POST /openclaw/results/deliver
GET /openclaw/capabilities
```

### 9.3 Message Formats

All messages use JSON format with OpenClaw schema compliance.

## 10. Testing and Validation

### 10.1 Contract Validation Tests

- Valid contracts accepted
- Invalid contracts rejected
- Missing fields handled gracefully

### 10.2 Integration Tests

- End-to-end contract execution
- Payment processing
- Status updates
- Error handling

### 10.3 Network Simulation

- Test with mock OpenClaw network
- Test multi-agent coordination
- Test failure scenarios
