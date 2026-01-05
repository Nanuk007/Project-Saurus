# Real-World Examples - Project Saurus Enhanced Intelligence

## Complete Usage Examples

### Example 1: Building a Full Web Application

**Task:** Build a web scraper with database storage

**Step 1: Deep Analysis**
```bash
python -m assistant.cli think-deep \
  "What's the best architecture for scraping 10k+ news articles daily, storing them, and querying them efficiently?"
```

**Output includes:**
- Problem breakdown (scalability, reliability, speed)
- Multiple approaches (direct scraping, queue system, distributed)
- Evaluation of each approach
- Recommended solution with reasoning

**Step 2: Task Planning**
```bash
python -m assistant.cli plan-task \
  "Build production-grade web scraper with PostgreSQL and REST API" 8
```

**Returns:**
```
Step 1: Design architecture and schema
  Action: Design database schema for articles
  Depends on: Nothing

Step 2: Setup project structure
  Action: Create project directories and dependencies
  Depends on: [1]

Step 3: Implement scraper module
  Action: Build web scraper with error handling
  Depends on: [1, 2]

... (continues through 8 steps)
```

**Step 3: Teach it about your preferences**
```bash
python -m assistant.cli learn-fact \
  "Use async/await for I/O operations" tech

python -m assistant.cli learn-fact \
  "Prefer PostgreSQL with SQLAlchemy ORM" database

python -m assistant.cli learn-fact \
  "Always include error recovery and logging" practices
```

**Step 4: Generate the code**
```bash
python -m assistant.cli generate-code \
  "Create asyncio-based web scraper for news sites with rate limiting, database persistence, and REST API endpoint" \
  python \
  --context "production system for financial news aggregation"
```

**Output:**
```
Code Quality Score: 94/100
Safety: ✓ SAFE (legitimate context detected)

Generated Code:
├── async web scraper with rate limiting
├── PostgreSQL integration with SQLAlchemy
├── Error recovery and retry logic
├── Comprehensive logging
└── FastAPI REST endpoint

Suggestions:
- Add request timeout handling (score -3)
- Consider circuit breaker pattern for reliability (score -3)
```

**Step 5: Review and improve**
```bash
# Copy the generated code, then review it
python -m assistant.cli review-code "code_from_above.py"

# Output shows:
# - Quality score breakdown
# - Specific issues
# - Improvement suggestions
```

---

### Example 2: Security Testing (Authorized)

**Task:** Audit your network for vulnerabilities

**Step 1: Learn the context**
```bash
python -m assistant.cli learn-fact \
  "Network assessment for 192.168.1.0/24" "security"

python -m assistant.cli learn-fact \
  "Authorized internal security audit" "authorization"
```

**Step 2: Generate security tools**
```bash
python -m assistant.cli generate-code \
  "Port scanner with service detection, vulnerability check against known CVEs, and report generation" \
  python \
  --context "authorized internal security assessment for network hardening"
```

**Output:**
- ✓ Code generated (context recognized as legitimate)
- ⚠ Warnings: "Network scanning - ensure this is authorized"
- Full implementation with:
  - Port scanning
  - Service detection
  - CVE lookup
  - JSON report generation
  - Error handling

**Step 3: Document findings**
```bash
python -m assistant.cli chat-live

> What vulnerabilities should I check for in SSH services?
```

The system now:
- Remembers it's a "security audit"
- Provides security-focused responses
- Learns about what you audit
- Can reference past security findings

---

### Example 3: Learning Your Preferences Over Time

**Session 1:**
```bash
# Teach it about your tech stack
python -m assistant.cli learn-fact \
  "Use TypeScript for all JavaScript projects" "language"

python -m assistant.cli learn-fact \
  "Prefer functional programming over OOP" "paradigm"

python -m assistant.cli learn-fact \
  "Always use testing framework (Jest for JS, pytest for Python)" "practice"

python -m assistant.cli learn-fact \
  "Deployment: Docker + Kubernetes" "devops"
```

**Session 2 (next day):**
```bash
# It remembers everything you taught it
python -m assistant.cli memory-list

Output:
Learned Facts (4 total):
[LANGUAGE] Use TypeScript for all JavaScript projects
  (accessed 1 time)

[PARADIGM] Prefer functional programming over OOP
  (accessed 1 time)

[PRACTICE] Always use testing framework (Jest for JS, pytest for Python)
  (accessed 1 time)

[DEVOPS] Deployment: Docker + Kubernetes
  (accessed 1 time)
```

**Session 3 (code generation):**
```bash
# Now when you ask for code, it automatically applies your preferences
python -m assistant.cli generate-code \
  "Create a user authentication module" \
  javascript

# Returns:
# - TypeScript (not JavaScript - learned preference!)
# - Functional programming patterns (learned preference!)
# - With Jest tests included (learned practice!)
# - Dockerfile included (learned deployment style!)
```

---

### Example 4: Complex Data Processing Pipeline

**Task:** ETL for financial data

**Step 1: Deep thinking about architecture**
```bash
python -m assistant.cli think-deep \
  "Design ETL pipeline for 1GB+ daily financial data with real-time dashboard requirements"
```

**Step 2: Plan it out**
```bash
python -m assistant.cli plan-task \
  "Build production financial data ETL with real-time streaming" 10
```

**Step 3: Generate components**

Part 1: Data ingestion
```bash
python -m assistant.cli generate-code \
  "Async data fetcher for financial APIs (Yahoo Finance, Alpha Vantage) with retry logic and rate limiting" \
  python \
  --context "production financial data aggregation"
```

Part 2: Processing
```bash
python -m assistant.cli generate-code \
  "Data validation and transformation pipeline with error handling and logging" \
  python
```

Part 3: Storage
```bash
python -m assistant.cli generate-code \
  "Efficient TimescaleDB schema and ORM models for financial time series data" \
  python
```

Part 4: API
```bash
python -m assistant.cli generate-code \
  "FastAPI REST endpoint with caching for financial queries" \
  python
```

**Step 4: Review quality**
```bash
# Review each component
python -m assistant.cli review-code "code_part1.py"
python -m assistant.cli review-code "code_part2.py"
# etc...

# Get quality scores and improvement suggestions for each
```

---

### Example 5: Error Recovery and Learning

**Scenario: You encounter an issue**

**Step 1: What went wrong?**
```bash
# When something fails
$ python -m assistant.cli chat \
  "I'm getting connection timeout errors when querying the database"

# Or directly ask for recovery
$ python -m assistant.cli recover-from-error \
  "ConnectionTimeout" \
  "PostgreSQL connection pool exhausted"
```

**Output:**
```
Suggested Recovery:
1. Increase connection pool size
2. Add connection timeout setting
3. Implement connection pooling (PgBouncer)
4. Check long-running queries blocking connections

This pattern recorded for future reference.
```

**Step 2: System learns from it**
```bash
# Now if you hit a similar error:
$ python -m assistant.cli recover-from-error \
  "ConnectionTimeout" \
  "similar context"

# Returns the learned solution immediately!
```

**Step 3: Memory of the lesson**
```bash
python -m assistant.cli memory-summary

# Shows:
Learned Facts: 15 total
...includes recorded errors and solutions from past sessions
```

---

### Example 6: Code Template Usage

**Get starting templates:**

```bash
# Python function template
python -m assistant.cli template python function

# Python class template  
python -m assistant.cli template python class

# Python API call template
python -m assistant.cli template python api_call

# Exception handling pattern
python -m assistant.cli template python exception_handling

# JavaScript async function
python -m assistant.cli template javascript function
```

Then use these as starting points:
```bash
python -m assistant.cli generate-code \
  "Enhance this template with authentication and rate limiting" \
  python
```

---

### Example 7: Full Development Workflow

**Day 1: Project Planning**
```bash
# 1. Think deeply about architecture
python -m assistant.cli think-deep \
  "Best way to build a real-time notification system?"

# 2. Plan the project
python -m assistant.cli plan-task \
  "Implement WebSocket notification service with subscriptions" 8

# 3. Store important facts
python -m assistant.cli learn-fact "Use WebSockets, not polling"
python -m assistant.cli learn-fact "Redis for pub/sub"
python -m assistant.cli learn-fact "PostgreSQL for persistence"
```

**Day 2: Component Generation**
```bash
# 1. Generate server
python -m assistant.cli generate-code \
  "FastAPI WebSocket server with authentication and subscription management" \
  python

# 2. Generate client
python -m assistant.cli generate-code \
  "JavaScript client for WebSocket notifications with auto-reconnect" \
  javascript

# 3. Generate database schema
python -m assistant.cli generate-code \
  "PostgreSQL + Redis schema for notification queuing and subscriptions" \
  sql
```

**Day 3: Testing & Review**
```bash
# 1. Review each component
python -m assistant.cli review-code "server.py"
python -m assistant.cli review-code "client.js"

# 2. Get improvement suggestions
# 3. Learn from the process
python -m assistant.cli learn-fact "Remember this successful pattern"

# 4. Export everything
python -m assistant.cli memory-export
```

**Day 4: Integration & Deployment**
```bash
# Ask system to help with integration
python -m assistant.cli chat \
  "How do I integrate all these components and what's the deployment strategy?"

# System remembers:
# - Your preferences (async, WebSockets, etc.)
# - Your tech stack (PostgreSQL, Redis)
# - Past solutions (from memory)
# - And provides integrated answer
```

---

### Example 8: Learning Different Domains

**Machine Learning Project:**
```bash
python -m assistant.cli learn-fact "TensorFlow is primary ML framework"
python -m assistant.cli learn-fact "Always use train/test/validation split"
python -m assistant.cli learn-fact "Prefer PyTorch for research"

python -m assistant.cli generate-code \
  "Build neural network classifier for image recognition" python
```

**Game Development Project:**
```bash
python -m assistant.cli learn-fact "Use Godot engine for indie games"
python -m assistant.cli learn-fact "GDScript is primary language"

python -m assistant.cli generate-code \
  "2D platformer game with physics and collision detection" gdscript
```

**Data Science Project:**
```bash
python -m assistant.cli learn-fact "Use pandas for data manipulation"
python -m assistant.cli learn-fact "Jupyter notebooks for exploration"

python -m assistant.cli generate-code \
  "Complete data pipeline with visualization and statistical analysis" python
```

The system learns different domains and applies context appropriately!

---

## Pro Tips

**Tip 1: Provide context for better results**
```bash
# Instead of:
python -m assistant.cli generate-code "API endpoint"

# Do:
python -m assistant.cli generate-code \
  "Create GraphQL mutation for user registration with OAuth2 integration" \
  python \
  --context "microservices architecture with PostgreSQL"
```

**Tip 2: Build memory incrementally**
```bash
# Teach facts as you discover preferences
python -m assistant.cli learn-fact "Lesson learned from project X"
# They accumulate and improve future responses
```

**Tip 3: Use deep reasoning for planning**
```bash
# Great for major architectural decisions
python -m assistant.cli think-deep "Should we use microservices or monolith?"
# System shows reasoning for each approach
```

**Tip 4: Generate, review, improve cycle**
```bash
# Generate initial code
python -m assistant.cli generate-code "API handler"

# Review it
python -m assistant.cli review-code "generated_code.py"

# Ask for improvements
python -m assistant.cli chat "Improve the generated code based on review findings"
```

**Tip 5: Export memory for training others**
```bash
# Share learned knowledge
python -m assistant.cli memory-export project_learnings.json

# New team member can import and use same knowledge
```

---

Your Saurus is now a full development partner! 🦖✨

Use it for planning, coding, learning, and improving - it gets smarter every day.
