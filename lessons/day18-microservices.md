# Day 18: Microservices

**Week 3: Distributed systems patterns · ~75 min**

## Why it matters
Most medium-to-large companies run microservices, and interviewers want to know you understand both the benefits and the costs. You have real experience here: you helped extract Data Mask from the Salesforce monolith into its own service.

## Learn

### 1. Monolith vs microservices
| | Monolith | Microservices |
|---|---|---|
| Deploy | One unit | Each service separately |
| Scaling | Scale everything together | Scale each service independently |
| Team autonomy | Teams share one codebase and release train | Teams own services end to end |
| Failure isolation | One bug can take everything down | Failures can be contained (with Day 16's patterns) |
| Complexity | In the code | In the network: latency, partial failure, distributed data |
| Data | One database, easy transactions and joins | Database per service, so data consistency gets hard |
| Debugging | One stack trace | Distributed tracing needed |

**Honest take:**
- **Start with a well-structured monolith.** Split it when team size, deploy contention or very different scaling needs make it worth it.
- **Small companies often move too early.** Many startups regret splitting into microservices before they needed to.

### 2. Splitting a monolith (the strangler fig pattern)
**Goal:** replace a system gradually instead of rewriting it all at once.

1. **Identify a bounded context:**
   - A part of the business with clear boundaries and its own data (for example, data masking).
2. **Put a routing layer in front:**
   - A facade or API (Application Programming Interface) gateway.
3. **Build the new service alongside the monolith:**
   - Move its data, often by syncing during a transition period.
4. **Shift traffic gradually:**
   - Use feature flags or percentage rollouts.
   - Compare outputs when possible ("shadow traffic").
5. **Remove the old code path.**

**Hard parts:**
- **Data ownership:** who owns which tables.
- **Breaking shared database access:** other code that read the same tables directly.
- **Backfills:** copying existing data into the new service.
- **Keeping both in sync** during the transition.
- **Backup and restore** for the new data store: *your S3 (Simple Storage Service) layer.*

### 3. How services communicate
- **Synchronous, with REST (Representational State Transfer) or gRPC (Google Remote Procedure Call):**
  - **Pros:** simple request/response.
  - **Cons:** couples services' availability. If B is down, A's call fails.
- **Asynchronous, with events through Kafka or queues:**
  - **Pros:** loose coupling, absorbs spikes.
  - **Cons:** eventual consistency; harder to trace.
- **Guideline:**
  - **Queries** ("get me X") → synchronous.
  - **State changes others react to** ("order placed") → events.

### 4. Supporting infrastructure
- **API gateway:**
  - A single entry point for clients.
  - Handles authentication, rate limiting and routing.
  - Can also combine several service calls into one response.
- **Service discovery:**
  - Services find each other's addresses dynamically.
  - Examples: DNS (Domain Name System), Consul, Kubernetes services.
- **Service mesh (Istio, Linkerd):**
  - Small proxies run alongside each service ("sidecars").
  - They handle retries, timeouts, mTLS (mutual Transport Layer Security) encryption and telemetry, so app code doesn't have to.
- **Config and secrets management:**
  - Store config separately from code, and keep secrets in a vault.
- **Deployment:**
  - Containers (Docker) and an orchestrator (Kubernetes).
  - Roll out safely with canary or blue-green deployments.

### 5. Data across services
- **Database per service:**
  - No service reads another service's tables directly; it calls that service's API.
- **Sagas, for transactions that span services:**
  - **Choreography:**
    - Each service reacts to the previous service's event.
    - **Pros:** simple; no central component.
    - **Cons:** the overall flow is hard to see.
  - **Orchestration:**
    - A central coordinator tells each service what to do next.
    - **Pros:** clearer flow and easier error handling.
    - **Cons:** the coordinator is one more component to build and run.
  - **Compensation:**
    - Every step needs an undo action.
    - **Example:** order created → payment charged → inventory reserve fails → refund the payment → cancel the order.
- **Transactional outbox** (Day 12) for publishing events reliably.
- **CQRS (Command Query Responsibility Segregation):**
  - Separate the write model from read-optimized views.
  - The views are updated from events.

### 6. Watch-outs
- **Distributed monolith:**
  - Services that must deploy together or call each other in long synchronous chains.
  - You get all the costs of microservices and none of the benefits.
- **Chatty services:**
  - Many small calls per request add latency.
  - **Fix:** batch the calls, or reconsider the service boundaries.
- **Cascading failures:**
  - Need the timeouts, circuit breakers and bulkheads from Day 16.

## Your story
Prepare a short version of the Data Mask extraction:
- **Why** it was moved out of the monolith (independent scaling, deploys, team ownership?).
- **Your part:** the Python/Pydantic S3 backup layer.
- **Challenges:** data migration, keeping behavior identical, rollout.

**Likely follow-ups:**
- "How did you make sure the new service behaved the same as the old code?"
- "How did backup and restore work?"
- "What would you do differently?"

## Exercise
1. Draw an e-commerce checkout as a saga: order, payment, inventory, shipping. Show the compensation steps when inventory fails. Draw both the choreography and the orchestration versions.
2. List 3 signals that a startup should *not* split into microservices yet.
3. You're extracting a "notifications" module from a monolith. Write the step-by-step migration plan using the strangler fig pattern.

## Check yourself
<details><summary>What's a "distributed monolith"?</summary>
A system split into services that are still tightly coupled: shared databases, deploys that must happen in lockstep, or long synchronous call chains. It has the costs of microservices without the independence.
</details>

<details><summary>Orchestration vs choreography: when to choose orchestration?</summary>
For complex flows with many steps and compensations, where you want the overall process visible in one place (for example, payment or onboarding workflows). Tools like Temporal are built for this.
</details>

## Read more
- Sam Newman, *Building Microservices* (Ch. 1–4) or *Monolith to Microservices*
- Martin Fowler: "StranglerFigApplication" and "MonolithFirst"
