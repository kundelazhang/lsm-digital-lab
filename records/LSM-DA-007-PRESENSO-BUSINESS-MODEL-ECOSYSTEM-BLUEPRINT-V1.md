# PRESENSO Business Model & Product Ecosystem Blueprint V1

- **Asset ID:** LSM-DA-007
- **Version:** 1.0
- **Date:** 2026-12-24
- **Portfolio:** LSM Digital Lab
- **Product direction:** Personal Awareness & Creation Platform
- **Lifecycle:** Strategic blueprint / validation planning
- **Status:** Drafted for strategic review; no implementation or market fit is implied
- **Related record:** `records/LSM-DA-007-PRESENSO-BUSINESS-BLUEPRINT-V1.md`

> **Evidence discipline.** This document distinguishes (A) user-confirmed product principles, (B) proposed product and business design, and (C) hypotheses requiring customer or market validation. No feature, customer demand, revenue, product-market fit, clinical outcome, or competitive advantage is claimed unless supported by evidence.

---

## 0. Executive summary

PRESENSO is being explored as a **Personal Awareness & Creation Platform**: a product that helps people notice and understand their lived experience, then turn discoveries into actions, learning, creative work, and shared value.

The proposed product combines two complementary engines:

1. **Awareness** — see and understand personal experience: time, attention, emotions, behaviours, recurring patterns, choices, and meaningful moments.
2. **DRCS** — turn discoveries into value through **Discover → Record → Create → Share**.

An AI Companion may help users organise material, connect observations, ask useful questions, and explore possible patterns. It must remain a mirror and guide, never a judge or authority over a person's life.

The commercial thesis is not “another journal” or “another habit tracker.” It is a possible system for **turning personal observations into better understanding and purposeful creation**. That thesis is attractive but unproven. The first business task is to find a narrow, valuable use case where people repeatedly obtain an outcome and some are willing to pay.

**Recommended sequence:**
- Begin with a focused, privacy-conscious B2C product experiment around reflection + DRCS capture-to-creation.
- Test outcome-oriented paid programmes as a faster way to learn what customers value.
- Validate DRCS separately with creators, founders, educators, and teams before building a general-purpose platform or API.
- Delay broad B2B, education, community-network effects, and white-label expansion until repeatable value is demonstrated.

The strategy is deliberately staged. PRESENSO should not become a collection of unrelated features or an engagement-maximisation product.

## 1. Strategic foundation

### 1.1 User-confirmed direction

The following are treated as confirmed direction from the product discussion:

- PRESENSO is concerned with awareness, personal understanding, adjustment, and increased autonomy.
- DRCS means **Discover, Record, Create, Share** and is an existing user-originated product mode.
- DRCS can be applied beyond positive emotions, including emotional records and management, discovery, and innovation.
- The product should support beauty, enjoyment, happiness, and high-value experiences as well as difficult emotions and problems.
- A user becoming more autonomous and needing the product less can count as success.
- AI must not claim certainty about a user's inner life or take the role of a life authority.

### 1.2 Strategic interpretation (proposal)

The proposed synthesis is:

**Awareness helps a person see. DRCS helps a person transform what they see into something useful.**

This creates a cycle rather than a linear funnel:

Discover → Record → Reflect / Connect → Create → Share → new Discoveries.

Awareness can operate throughout the cycle: noticing what matters, understanding context, and deciding whether or how to act.

### 1.3 Mission and positioning

**Working positioning:** PRESENSO — Personal Awareness & Creation Platform.

**Working value proposition:** Understand what matters in your life, turn discoveries into meaningful action and creation, and remain in charge of your own choices.

**Brand principle under consideration:** “Designed to Let You Go.” This is a proposed expression of the autonomy philosophy, not a final approved tagline.

**Non-goal:** PRESENSO is not positioned as a medical device, psychotherapy service, crisis service, diagnostic tool, or replacement for qualified mental-health care.

## 2. Customer and problem hypotheses

Do not target “everyone who wants a better life” at launch. Select a segment with a recognisable problem, a reachable community, and a measurable outcome.

### 2.1 Candidate segments

| Segment | Job / problem hypothesis | Potential first outcome | Priority for discovery |
|---|---|---|---|
| Reflective knowledge workers and creators | Thoughts, experiences, and ideas are scattered; reflection does not reliably become action or output | Turn weekly observations into one clear insight and one created outcome | High |
| Founders and independent professionals | Decisions, experiments, lessons, and ideas are fragmented across tools | Capture decisions and convert lessons into experiments or assets | High for DRCS test |
| People navigating a life or work transition | They want to understand patterns, priorities, and next steps without being judged | A clearer personal picture and a self-chosen next step | High for qualitative discovery; sensitive use case |
| Educators and learners | Learning notes do not consistently become original work or shared understanding | Turn learning discoveries into an artefact and explanation | Medium |
| Teams and organisations | Ideas are collected but not consistently developed, tested, and shared | Move selected ideas from observation to experiment and learning | Later B2B discovery |

These are candidate segments, not validated customer profiles. “People in emotional difficulty” should not be targeted through promises of treatment or recovery.

### 2.2 Problem statements to test

1. People collect notes, mood logs, bookmarks, and ideas but struggle to connect them.
2. Reflection tools often help people record or feel heard, but the user may still lack a clear next action or creative output.
3. Idea tools may capture suggestions without supporting the whole journey from discovery to learning and value realization.
4. People want continuity and useful recall, but may distrust systems that infer too much from sensitive personal records.
5. Some users may prefer a finite, outcome-based programme over an indefinite subscription.

The existence and severity of each problem must be tested in interviews and observed workflows.

## 3. Product architecture proposal

This is a conceptual architecture for design exploration. It is not a statement about the current source code or implemented capabilities.

### 3.1 Layer model

| Layer | Responsibility | Design rule |
|---|---|---|
| Experience layer | Web/mobile experiences, prompts, timelines, workspaces | Calm, accessible, low-friction; no coercive engagement loops |
| Awareness engine | Capture and review time, attention, feelings, behaviours, choices, patterns | Observations and interpretations must be distinguishable |
| DRCS engine | Discover, Record, Create, Share workflow | Reusable workflow with domain-specific templates |
| AI Companion | Summarise, retrieve, connect, question, suggest experiments | User-controlled, explainable, uncertainty-aware |
| Personal data and memory | User records, artefacts, preferences, confirmed insights | User ownership, export, deletion, consent, retention controls |
| Integration layer | Import/export, calendar, notes, files, API | Least privilege and explicit permission |

### 3.2 Awareness capabilities to explore

- Quick capture of a moment, thought, feeling, activity, or decision.
- Optional time and attention reflection.
- Emotion vocabulary and context recording without forcing a positive reframing.
- Personal review over a chosen period.
- Pattern suggestions with links to supporting records.
- User confirmation, correction, or rejection of AI interpretations.
- Self-chosen experiments and follow-up reflection.

### 3.3 DRCS capabilities to explore

- **Discover:** prompts, free capture, observation, questions, opportunity spotting.
- **Record:** structured or unstructured notes, source/context, tags, media, links.
- **Create:** transform selected records into a plan, experiment, draft, solution, lesson, or other artefact.
- **Share:** user-selected export, private collaboration, publication, or team sharing.
- **Feedback loop:** feedback and results can become new records and discoveries.

Do not require every item to pass through all four stages. Users may stop, keep something private, or return later.

### 3.4 Domain packs (hypotheses)

| Domain pack | Example workflow | Main safeguard |
|---|---|---|
| Emotional Awareness | Notice → name/contextualise → record → choose response → reflect | Not diagnosis or treatment |
| Joy & Meaning | Notice meaningful moments → preserve → create rituals/artefacts → optionally share | No forced gratitude or positivity |
| Innovation | Notice anomaly/opportunity → record evidence → combine ideas → prototype → share/test | Track evidence, assumptions, and outcomes |
| Learning | Discover question → record sources/notes → create explanation/project → share | Preserve source attribution |
| Life Reflection | Review events/choices → identify possible patterns → choose experiment | User defines values and goals |
| Team Discovery | Capture observations → curate ideas → experiment → share learning | Confidentiality and anti-surveillance rules |

The common engine should only be built where repeated user needs justify it. Avoid over-generalising the data model too early.

## 4. AI Companion: role, limits, and trust

### 4.1 Useful roles

- **Mirror:** reflect the user's own words and ask clarifying questions.
- **Librarian:** retrieve and organise the user's chosen records.
- **Pattern explorer:** suggest possible connections with traceable examples.
- **Reflection guide:** help compare options and articulate values.
- **Creation partner:** help turn selected discoveries into drafts, plans, experiments, or artefacts.
- **Learning companion:** summarise what an experiment produced and what remains uncertain.

### 4.2 Required behaviour

- Use language such as “one possible pattern” rather than “you are the kind of person who…”.
- Show which records support a suggested pattern.
- Ask the user to confirm important personal interpretations before treating them as durable profile facts.
- Allow AI off, record-level AI exclusion, and deletion/export.
- Do not infer diagnoses, manipulate vulnerable users, or use emotional records for advertising.
- Never claim that an AI insight is a clinical assessment or guaranteed outcome.
- Present crisis or severe/persistent distress as outside product scope and direct users to appropriate human/professional support where relevant.

### 4.3 Privacy and data governance requirements

Before storing sensitive personal records at scale, define:
- Data classification and minimisation.
- Encryption in transit and at rest; assess end-to-end encryption feasibility and trade-offs.
- Explicit consent for AI processing and third-party model providers.
- Retention, deletion, export, backup, and account-closure processes.
- Access controls, auditability, incident response, and vendor review.
- Separate private personal space from any community or employer workspace.
- No employer access to individual emotional journals or private reflections.

Privacy and trust are core product requirements, not later marketing features. Legal review is required for launch markets and sensitive-data processing.

## 5. Business model portfolio

All models below are hypotheses. The business should not launch all of them simultaneously.

### 5.1 Model comparison

| Model | Buyer | What is sold | Revenue pattern | Readiness |
|---|---|---|---|---|
| B2C SaaS | Individual | Personal workspace, history, review, AI assistance, domain packs | Monthly/annual subscription | First candidate |
| Outcome programmes | Individual | Finite 7/14/21/30-day guided experience or toolkit | One-time purchase / cohort fee | Fast validation candidate |
| Creator / founder DRCS | Independent professional | Idea-to-output workspace, project reflection, reusable workflows | Subscription / paid templates | Strong DRCS test |
| B2B team innovation | Team / organisation | Facilitated DRCS workflow, idea experiments, learning records | Pilot fee, seats, annual licence | Later |
| Education | School / educator / learner | Learning reflection and portfolio workflows | Institution licence / classroom seats | Later |
| Community / membership | Individuals / groups | Facilitated circles, events, shared projects | Membership / event fees | Only after organic demand |
| API / white-label | Software vendor / institution | Embedded DRCS workflows and services | Platform fee, usage, licence | Later, after stable engine |
| Digital products | Individual / professional | Templates, workbooks, prompt packs, cards, playbooks | One-time sales / licensing | Low-cost experiment |

### 5.2 Recommended initial offer ladder

1. **Free core:** basic capture and user-controlled export; enough value to understand the product.
2. **Paid individual plan:** deeper review, cross-record retrieval, advanced DRCS workspaces, optional AI capacity.
3. **Finite programme:** one clear result with a defined start and finish, e.g. a reflection-to-action sprint or an innovation discovery sprint.
4. **Professional / team pilot:** only after interviews reveal a specific workflow and buyer.

The free tier should not hold a user's own records hostage. Paid features should add ongoing value, not remove access to personal data.

### 5.3 Pricing hypotheses (not prices or commitments)

Competitor listings and comparison pages reviewed during this planning pass show dedicated AI journaling subscriptions commonly positioned in the approximate US$8–15/month band, with annual discounts in some cases. These are indicative third-party comparisons, not a complete market survey and not a direct measure of PRESENSO willingness to pay. Source examples include Reflection's own comparison article and a Mindsera comparison updated in 2026:
- https://www.reflection.app/blog/ai-journaling-apps-compared
- https://mindsera.com/articles/the-7-best-ai-journaling-apps-in-2026-tested

Initial price tests to consider after customer interviews:
- Individual subscription: test several price points around a low double-digit monthly USD anchor, with an annual option; validate by actual checkout intent, not survey enthusiasm alone.
- Finite programme: test a one-time price against a clearly stated outcome and delivery cost.
- Team pilot: quote only after confirming buyer, seats, facilitation/support burden, privacy requirements, and measurable value.

Do not copy competitor prices mechanically. Regional purchasing power, AI inference cost, customer segment, retention, and support burden matter.

## 6. Competitive landscape and differentiation hypothesis

### 6.1 Adjacent categories

**AI journaling and reflection:** Reflection, Rosebud, Mindsera, Day One, Stoic and others offer some combination of journaling, guided reflection, AI conversation, pattern insights, mood tracking, or memory. Recent comparison material describes Reflection's AI Coach and journal-wide insights, Rosebud's conversational reflection and weekly insights, and Mindsera's frameworks and pattern analysis. Vendor-authored or vendor-affiliated comparisons may be biased; feature and price details change.
- https://www.reflection.app/blog/ai-journaling-apps-compared
- https://mindsera.com/articles/the-7-best-ai-journaling-apps-in-2026-tested

**Mood and wellbeing tracking:** Products such as Daylio, How We Feel, Moodfit and similar apps focus on mood capture, vocabulary, trends, or structured check-ins. PRESENSO should not assume this market is underserved without direct user research.

**Innovation and idea management:** Enterprise tools organise idea intake, prioritisation, execution, and value realisation. Gartner's overview describes the category as managing ideas from generation through selection, action, impact measurement, and commercialisation. This suggests DRCS has conceptual adjacency to an established B2B category, but also faces mature competitors and procurement complexity.
- https://www.gartner.com/reviews/market/innovation-management-tools
- https://innovationcast.com/blog/innovation-management-software

### 6.2 Differentiation hypothesis

Potential differentiation is not merely “AI journaling.” It may come from:
- Connecting personal awareness with a repeatable discovery-to-creation workflow.
- Applying DRCS across emotional, creative, learning, and innovation domains.
- Treating the user as the decision-maker and preserving the right to pause or leave.
- Turning records into user-chosen artefacts and experiments, not only AI commentary.
- Offering a coherent method across personal and professional contexts without collapsing privacy boundaries.

These are hypotheses. Competitors may already support parts of them. Differentiation must be demonstrated through workflow comparison, user outcomes, and willingness to pay.

## 7. Go-to-market and validation plan

### Phase 0 — Problem discovery (2–4 weeks; proposed)

Interview 12–20 people across two candidate groups:
- Reflective knowledge workers / creators.
- Founders / independent professionals using notes and idea tools.

Ask about recent real behaviour, not hypothetical interest:
- Show me the last time you captured an important observation or idea.
- Where did it go afterwards?
- Did it lead to an action, decision, creation, or sharing?
- What was difficult or abandoned?
- What tools are currently paid for?
- What information would you never entrust to an AI service?

Deliverable: ranked problem statements, current workarounds, language used by customers, and disconfirming evidence.

### Phase 1 — Concierge / clickable workflow test (2–4 weeks; proposed)

Test only two workflows:
1. **Personal awareness:** capture → review → user-confirmed insight → self-chosen small experiment.
2. **Innovation DRCS:** discover → record evidence → create a small artefact/prototype → share for feedback.

Use manual or low-code support where possible. Do not build a broad platform before the workflow is proven.

### Phase 2 — Paid validation (4–8 weeks; proposed)

Offer one finite programme or paid pilot. Require a real payment or a meaningful buyer commitment. Measure:
- Activation: did the user complete a first meaningful capture?
- Value: did they identify a useful insight or create an artefact?
- Action: did they take a self-chosen next step?
- Return: did they voluntarily return because the workflow remained useful?
- Trust: did they understand and accept data/AI handling?
- Payment: did they pay, renew, or refer someone without coercive prompts?

Avoid optimising DAU, streaks, or time spent as primary success metrics.

### Phase 3 — Focused MVP (only after evidence)

Build the smallest product that supports the validated workflow end-to-end. Instrument product events minimally and transparently. Establish deletion/export and consent before scaling sensitive data collection.

### Phase 4 — Expansion gates

- Expand B2C domains only when the shared engine produces repeatable outcomes.
- Start B2B pilots only with a named buyer and clear privacy boundary.
- Build API/white-label only after stable schemas, access controls, documentation, and at least two credible integration use cases.
- Build community only when users independently ask to share or collaborate; never make public sharing the default.

## 8. Metrics and evidence framework

### North-star outcome (proposal)

**Meaningful user-chosen transformations per active participant** — a confirmed insight, action, learning artefact, experiment, or creation that the user says was useful.

This is a proposed outcome metric, not a current measured metric.

### Supporting measures

| Dimension | Measure | Guardrail |
|---|---|---|
| Discovery | Useful discoveries captured | Do not reward volume over relevance |
| Reflection | User-confirmed insights | AI suggestions are not counted as facts |
| Creation | Artefacts, experiments, or actions completed | Quality and usefulness matter more than count |
| Sharing | Voluntary shares or feedback received | Private by default |
| Autonomy | User reports greater clarity or ability to act | Do not equate dependency with success |
| Trust | Consent comprehension, export/deletion success, privacy incidents | Zero tolerance for deceptive consent |
| Commercial | Paid conversion, renewal, gross margin, support cost | Revenue must not depend on manipulation |
| Sustainability | Voluntary return, healthy pause/exit, referral | Low-frequency use may be healthy |

### Evidence labels

Every dashboard, pitch, and roadmap should label claims as:
- **Observed:** directly witnessed or instrumented.
- **User-reported:** stated by a participant.
- **Inferred:** interpretation from evidence.
- **Hypothesis:** not yet tested.
- **Decision:** explicitly approved by the owner.

## 9. Operating model and resource discipline

PRESENSO is part of the wider LSM multi-product portfolio. It should not automatically compete with the current primary commercial focus, K-Ticket, for scarce founder attention.

Recommended operating rules:
- Keep PRESENSO in strategic planning and low-cost validation until a clear signal emerges.
- Assign one accountable product owner and explicit experiment budgets.
- Reuse shared LSM capabilities only where they reduce cost without creating unnecessary platform complexity.
- Register research, prototypes, code, designs, datasets, and validated workflows as separate versioned digital assets where appropriate.
- Each new domain or feature needs a problem statement, user evidence, owner, cost, and success/stop condition.
- Do not create a separate paid infrastructure or production service without explicit approval.

## 10. Risks and mitigations

| Risk | Why it matters | Mitigation |
|---|---|---|
| Scope explosion | Awareness + DRCS can apply almost everywhere | Start with two workflows and one primary segment |
| Weak differentiation | Journaling and idea management are established categories | Validate a distinctive end-to-end outcome |
| Sensitive-data exposure | Personal reflections can be highly sensitive | Minimise data, consent, strong access controls, export/delete |
| AI overreach | False psychological certainty can harm trust | Uncertainty language, source links, user confirmation |
| Wellness/clinical confusion | Users may interpret reflection as treatment | Clear non-clinical scope and referral boundaries |
| Engagement dark patterns | Conflicts with autonomy mission | No guilt streaks, fear-based retention, or forced sharing |
| High AI costs | Long-context memory and inference can erode margin | User-controlled AI, tiered usage, retrieval efficiency, cost monitoring |
| B2B surveillance | Employer use could compromise employee privacy | Separate personal/private spaces; no individual emotion reporting |
| Founder attention fragmentation | Too many ideas reduce execution quality | Stage gates and portfolio priority rules |
| Premature platform/API | Generalisation before proof creates complexity | Build API only after repeated use cases and stable contracts |

## 11. Roadmap and decision gates

| Stage | Work | Exit condition |
|---|---|---|
| V1.0 Blueprint | Define strategy, hypotheses, models, safeguards | Owner reviews and approves scope |
| Discovery | 12–20 interviews and workflow observations | One or two urgent problems with repeated evidence |
| Experiment | Two concierge/clickable workflows | Users complete and report meaningful value |
| Paid test | One finite offer or pilot | Real payment / buyer commitment and acceptable delivery cost |
| MVP | Build only validated core workflow | Repeatable outcome, trust, and sustainable cost |
| Expansion | Add domains, B2B, API, or community selectively | Each expansion has its own evidence and owner |

Stop or redesign an experiment if users do not experience meaningful value, privacy trust is inadequate, delivery costs exceed plausible revenue, or the product requires manipulative engagement to retain users.

## 12. Decisions required before implementation

The following are intentionally left open:
1. Initial customer segment and first use case.
2. Whether the first test is personal awareness, creator/founder DRCS, or a paired test of both.
3. Data architecture, privacy model, AI provider, and retention defaults.
4. Pricing and packaging after customer discovery.
5. Brand tagline and final positioning.
6. MVP scope, delivery platform, and technical architecture.
7. Whether and when to update the live Digital Asset Registry dashboard.

No production code changes, deployment, paid API use, database migration, or external customer-data processing is authorised by this blueprint alone.

## 13. Immediate next actions

1. Review and approve or amend the strategic positioning and autonomy principles.
2. Select two candidate customer segments for discovery, not development.
3. Prepare an interview script and a simple evidence log.
4. Conduct the first customer interviews and record disconfirming evidence.
5. Choose one paid-validation experiment only after discovery.
6. Update this document with dated decisions and evidence; maintain version history.

---

## Research notes and sources

This initial desk-research pass is directional, not exhaustive. Some sources are vendor-authored or vendor-affiliated and should be treated as potentially biased. Prices and features can change and must be rechecked against official product pages before commercial decisions.

- Reflection, “Best AI Journaling Apps of 2026: Reflection vs Rosebud vs Mindsera” (2026-12-01): https://www.reflection.app/blog/ai-journaling-apps-compared
- Mindsera, “7 best AI journaling apps in 2026: prices and free plans” (2026): https://mindsera.com/articles/the-7-best-ai-journaling-apps-in-2026-tested
- Gartner Peer Insights, “Innovation Management Tools Reviews and Ratings”: https://www.gartner.com/reviews/market/innovation-management-tools
- InnovationCast, “6 Innovation & Idea Management Software (2026 Comparison)”: https://innovationcast.com/blog/innovation-management-software

**Archive and release note:** This is a planning document saved on the dedicated archival branch `archive/presenso-business-blueprint-v1`. It is not merged into `main`, is not published to the live Digital Asset Registry dashboard, and does not authorise production implementation or deployment.
