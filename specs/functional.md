# Chimera Functional Specifications

## 1. Agent Roles and Responsibilities

### 1.1 Planner Agent

**Purpose**: Decompose high-level goals into executable tasks and coordinate worker execution.

**Responsibilities**:
- Accept high-level objectives (e.g., "Create content about trending AI topics this week")
- Decompose objectives into atomic tasks
- Assign tasks to appropriate worker agents
- Monitor task progress and replan when necessary
- Maintain task dependency graphs
- Escalate to humans when objectives are ambiguous or infeasible

**Inputs**:
- High-level goals from humans or external systems
- Current system state (trending topics, content history, engagement metrics)
- Available worker capabilities

**Outputs**:
- Task plans with dependencies
- Task assignments to workers
- Replanning decisions when tasks fail or conditions change

**Constraints**:
- Must produce deterministic task decompositions (same input → same plan)
- Plans must respect resource limits (budget, time, worker availability)
- Cannot execute tasks directly; must delegate to workers

### 1.2 Worker Agents

**Purpose**: Execute atomic tasks in parallel with high throughput.

**Types of Workers**:
- **Trend Research Worker**: Discovers trending topics using semantic search and external APIs
- **Script Generation Worker**: Creates video scripts based on trends and persona constraints
- **Media Generation Worker**: Produces video content from scripts
- **Publishing Worker**: Publishes content to social platforms
- **Engagement Worker**: Monitors and responds to audience engagement

**Responsibilities**:
- Execute assigned tasks atomically
- Report task completion status
- Submit outputs to Judge agents for validation
- Operate statelessly (no persistent memory between tasks)

**Inputs**:
- Task specifications from Planner
- Required context (trends, scripts, media files)
- Persona constraints and brand guidelines

**Outputs**:
- Task results (trend reports, scripts, video files, publishing confirmations)
- Execution metadata (time taken, resources used, confidence estimates)

**Constraints**:
- Must be stateless (state stored in Redis/Memory layer)
- Cannot approve or publish content directly
- Must submit all outputs to Judge for validation

### 1.3 Judge Agent

**Purpose**: Governance layer that validates outputs against specifications and safety policies.

**Responsibilities**:
- Validate worker outputs against functional specifications
- Check persona consistency and brand alignment
- Apply safety policies (content moderation, sensitive domain detection)
- Assign confidence scores to outputs
- Route outputs based on confidence thresholds
- Request retries when outputs fail validation
- Escalate to humans when confidence is low or policies require it

**Validation Criteria**:
- Functional correctness (does output meet task requirements?)
- Persona alignment (does content match brand voice?)
- Safety compliance (no harmful, illegal, or inappropriate content)
- Quality thresholds (readability, coherence, production value)
- Specification adherence (follows defined formats and constraints)

**Confidence Scoring**:
- Range: 0.0 to 1.0
- Factors: specification compliance, quality metrics, safety checks, historical performance
- Must be deterministic and auditable

**Routing Rules**:
- Confidence > 0.90 → Automatic approval, proceed to publishing
- Confidence 0.70–0.90 → Asynchronous human review queue
- Confidence < 0.70 → Automated retry or replanning
- Sensitive domains (finance, health, politics) → Always human review regardless of confidence

**Constraints**:
- Cannot modify worker outputs; only approve, reject, or request retry
- All decisions must be logged and auditable
- Must operate independently of Planner and Workers

### 1.4 CFO Judge (Specialized Judge)

**Purpose**: Financial governance and economic oversight.

**Responsibilities**:
- Monitor agent wallet balances and transactions
- Enforce budget limits per agent and per task type
- Detect spending anomalies
- Approve or reject financial transactions
- Escalate unusual spending to humans
- Generate financial reports

**Constraints**:
- All agent transactions must pass through CFO Judge
- Cannot exceed predefined budget limits without human approval

## 2. Workflow Definitions

### 2.1 Content Creation Workflow

1. **Goal Input**: Human or external system provides high-level content goal
2. **Planning**: Planner decomposes goal into tasks:
   - Research trending topics
   - Generate script
   - Create video
   - Publish content
3. **Execution**: Workers execute tasks in parallel where possible:
   - Trend Research Worker discovers topics
   - Script Generation Worker creates script (depends on trend research)
   - Media Generation Worker creates video (depends on script)
4. **Validation**: Judge validates each output:
   - Trend report validation
   - Script validation
   - Video validation
5. **Publishing**: Publishing Worker publishes approved content
6. **Monitoring**: Engagement Worker monitors audience response

### 2.2 Human-in-the-Loop Workflow

1. **Output Generation**: Worker produces output
2. **Judge Evaluation**: Judge assigns confidence score
3. **Routing Decision**:
   - High confidence (>0.90) → Auto-approve
   - Medium confidence (0.70–0.90) → Queue for human review
   - Low confidence (<0.70) → Request retry or replan
   - Sensitive domain → Always queue for human review
4. **Human Review** (if required):
   - Human reviews queued outputs
   - Human approves, rejects, or requests modifications
   - Approved outputs proceed to next stage
5. **Audit Trail**: All routing decisions logged

### 2.3 Replanning Workflow

1. **Failure Detection**: Task fails or produces invalid output
2. **Failure Analysis**: Planner analyzes failure reason
3. **Replanning Decision**:
   - Retry with same worker → If transient failure
   - Retry with different worker → If worker-specific issue
   - Modify plan → If requirements changed
   - Escalate to human → If fundamental issue
4. **Plan Update**: Planner generates new plan
5. **Execution**: Workers execute updated plan

## 3. Content Generation Requirements

### 3.1 Trend Research

- Must identify trending topics relevant to target audience
- Must use semantic search to discover related content
- Must filter out irrelevant or low-quality trends
- Must provide trend metadata (source, relevance score, engagement metrics)

### 3.2 Script Generation

- Must align with defined persona and brand voice
- Must be appropriate length for target platform
- Must include engaging hooks and clear structure
- Must avoid sensitive topics unless explicitly approved
- Must be factually accurate (when factual claims are made)

### 3.3 Media Generation

- Must produce video content matching script
- Must meet platform-specific technical requirements (resolution, format, duration)
- Must maintain consistent visual style and branding
- Must include appropriate captions and metadata

### 3.4 Publishing

- Must publish to correct platform accounts
- Must include required metadata (hashtags, descriptions, scheduling)
- Must respect platform rate limits and policies
- Must confirm successful publishing and log publication events

## 4. Engagement Management

### 4.1 Monitoring

- Monitor comments, likes, shares, and other engagement metrics
- Track audience sentiment and feedback
- Identify trending content and audience preferences
- Detect negative feedback or issues requiring response

### 4.2 Response Generation

- Generate appropriate responses to audience engagement
- Maintain persona consistency in responses
- Escalate sensitive or complex interactions to humans
- Avoid automated responses that could cause reputation damage

## 5. Persona and Brand Constraints

### 5.1 Persona Definition

- Voice and tone guidelines
- Topic preferences and boundaries
- Interaction style (formal, casual, humorous, etc.)
- Visual identity and branding requirements

### 5.2 Enforcement

- Judge agents validate all outputs against persona constraints
- Workers must receive persona specifications as input
- Violations result in rejection and retry requests

## 6. Safety and Compliance

### 6.1 Content Safety

- No harmful, illegal, or inappropriate content
- No misinformation or unverified claims
- No content that violates platform terms of service
- Respect for intellectual property rights

### 6.2 Sensitive Domain Handling

- Finance, health, and political content always require human review
- Medical or financial advice must include appropriate disclaimers
- Political content must comply with applicable regulations

### 6.3 Audit and Traceability

- All agent actions must be logged
- All decisions must be auditable
- All content must be traceable to source inputs and decisions

## 7. Performance Requirements

### 7.1 Throughput

- System must support parallel execution of multiple workflows
- Workers must execute tasks within defined time limits
- Judge validation must not become a bottleneck

### 7.2 Quality

- Content must meet minimum quality thresholds
- Error rates must remain below defined limits
- System must improve over time through learning

### 7.3 Reliability

- System must handle failures gracefully
- Critical workflows must have retry mechanisms
- System must maintain availability during partial failures
