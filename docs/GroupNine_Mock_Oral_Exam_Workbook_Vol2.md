# Group Nine Mock Oral Exam Workbook - Volume 2

Version: Advanced Cross-Exam Edition
Purpose: Train for difficult panel follow-up chains and trap questions
How to use:
1. Answer each primary question in under 25 seconds.
2. Answer each follow-up in under 15 seconds.
3. Keep your answer structure: claim, evidence, risk control.

## 1. AI Trap Round (Primary + Follow-Up Chains)

Q1. Panel says: Your AI confidence is high, but output is wrong. Why trust your system?
Follow-up A: Is confidence meaningless then?
Follow-up B: What concrete control prevents damage?

Q2. Why not use YOLO or detector-only architecture?
Follow-up A: Is your method outdated?
Follow-up B: What is your performance trade-off argument?

Q3. How does your system behave when item appearance changes by season?
Follow-up A: Is this model drift?
Follow-up B: What retraining policy would you enforce?

Q4. Why is manual fallback not evidence that AI failed?
Follow-up A: Does fallback reduce innovation value?
Follow-up B: Why should panel accept hybrid autonomy?

Q5. How do you avoid overfitting with small profile data?
Follow-up A: Do you have enough class diversity?
Follow-up B: What quality gate do you apply before training?

Q6. What is your explanation when similar produce classes confuse the model?
Follow-up A: Why not merge classes?
Follow-up B: How do you keep user trust in this case?

Q7. If AI is uncertain, why not block checkout?
Follow-up A: Would blocking improve correctness?
Follow-up B: How does this affect operations?

Q8. What is the true contribution of AI in your project?
Follow-up A: Is it only cosmetic speed?
Follow-up B: What measurable operational value does it add?

Q9. How do you justify KNN in modern ML contexts?
Follow-up A: Is this academically weak?
Follow-up B: Why is engineering appropriateness more important here?

Q10. What if panel asks for interpretability?
Follow-up A: Can you explain one prediction path?
Follow-up B: What limits do you acknowledge honestly?

## 2. Cloud and Data Integrity Trap Round

Q11. Is eventual consistency acceptable for commerce?
Follow-up A: What if owner report is stale?
Follow-up B: How do you communicate this to stakeholders?

Q12. How do you defend no-data-loss claim under outage?
Follow-up A: What if device storage fails?
Follow-up B: What layered redundancy exists today?

Q13. Why keep both local DB and cloud data?
Follow-up A: Is this duplication unnecessary?
Follow-up B: What risk does single-store design create?

Q14. What if sync queue grows indefinitely?
Follow-up A: How detect early?
Follow-up B: What operator action resolves it?

Q15. How do retries avoid duplicate cloud writes?
Follow-up A: Is idempotency guaranteed?
Follow-up B: What is your practical mitigation if not perfect?

Q16. Why do you need Backfill Old Sales if queue exists?
Follow-up A: Does this indicate design weakness?
Follow-up B: What scenario makes backfill essential?

Q17. Could cloud receiver become a bottleneck?
Follow-up A: How would you scale it?
Follow-up B: What metrics would trigger scaling?

Q18. Why use SQL views for reports instead of app-side aggregation?
Follow-up A: Are views less flexible?
Follow-up B: What consistency benefits do views give?

Q19. If cloud data is wrong, who is source of truth?
Follow-up A: What is reconciliation process?
Follow-up B: How does owner audit a disputed receipt?

Q20. What is the biggest cloud risk you still accept?
Follow-up A: Why accepted in thesis scope?
Follow-up B: How would production version reduce it?

## 3. Architecture Defense Round (Design Choice Pressure)

Q21. Why desktop-first app and not browser POS?
Follow-up A: Is desktop harder to maintain?
Follow-up B: What hardware advantage does desktop give?

Q22. Why modular architecture for thesis-size project?
Follow-up A: Is it over-engineering?
Follow-up B: Which failure did modularity prevent?

Q23. What if panel says this is system integration only?
Follow-up A: Where is original engineering thinking?
Follow-up B: Which decisions show innovation in reliability?

Q24. Why not force cloud success before checkout completion?
Follow-up A: Does that improve correctness?
Follow-up B: What operational damage would that cause?

Q25. Why keep both owner local reports and cloud reports?
Follow-up A: Is that redundant UI?
Follow-up B: What failure case does this duality solve?

Q26. How does your architecture support maintainability after thesis?
Follow-up A: Who can maintain it quickly?
Follow-up B: Which module changes least often?

Q27. What hidden coupling risks remain?
Follow-up A: How would you reduce coupling further?
Follow-up B: What is realistic for current timeline?

Q28. What startup issue did you solve recently that proves design maturity?
Follow-up A: What root cause analysis did you do?
Follow-up B: How did you ensure non-regression?

Q29. What does graceful degradation mean in your system?
Follow-up A: Give one concrete degraded path.
Follow-up B: Why does this impress industry panelists?

Q30. If asked to simplify architecture by 30 percent, what do you remove?
Follow-up A: What would be the trade-off?
Follow-up B: Which reliability guarantee would weaken?

## 4. Hardware and Operations Trap Round

Q31. Why trust affordable hardware for commercial use?
Follow-up A: What quality controls compensate for cost?
Follow-up B: What operational SOP do you recommend?

Q32. How do you justify camera fixed mapping implementation?
Follow-up A: Why not let OS assign naturally?
Follow-up B: What user pain did this remove?

Q33. How do you defend scale reading accuracy under noise?
Follow-up A: What filtering strategy is used?
Follow-up B: How do you explain calibration to non-technical panel?

Q34. What if printer hardware is absent on defense day?
Follow-up A: Is the demo invalid?
Follow-up B: What fallback proof do you show?

Q35. What if one camera fails mid-demo?
Follow-up A: Can AI still operate?
Follow-up B: What narrative keeps confidence high?

Q36. Why does ops checklist matter for thesis defense?
Follow-up A: Is this not purely engineering?
Follow-up B: Why is operational readiness part of quality?

Q37. What preventive maintenance steps are critical weekly?
Follow-up A: Which are technical?
Follow-up B: Which are procedural?

Q38. How do you communicate limitations without looking weak?
Follow-up A: What sentence pattern works best?
Follow-up B: Give one example answer.

Q39. What single hardware risk is most likely in live demo?
Follow-up A: Immediate mitigation?
Follow-up B: Long-term mitigation?

Q40. What is your fastest recovery play when things go wrong live?
Follow-up A: Who in team executes each step?
Follow-up B: What line should presenter say while recovering?

## 5. Confidence Script Templates

Template A: Claim + Mechanism + Guardrail
1. Claim: Our system prioritizes continuity.
2. Mechanism: Local-first commit and async queue sync.
3. Guardrail: Manual fallback and status monitoring.

Template B: Limitation + Mitigation + Roadmap
1. Limitation: Recognition degrades in hard lighting.
2. Mitigation: Confidence gating and manual mode.
3. Roadmap: Better segmentation and retraining policy.

Template C: Why this design
1. We selected this approach for practical deployment constraints.
2. It reduces operational risk.
3. It keeps user control while adding intelligence.

## 6. Answer Key - Condensed Gold Responses

For AI trap questions:
1. Confidence is informative, not absolute; operational safeguard is human confirmation plus fallback.
2. Our AI stack is chosen for fast incremental updates and low operational friction.
3. Model drift is handled by profile refresh workflow and retraining cadence.

For cloud trap questions:
1. Local DB is truth; cloud is eventual mirror.
2. Queue and retries preserve recoverability under outage.
3. Views convert raw events into owner-level decision metrics.

For architecture trap questions:
1. Offline-first is a business continuity decision.
2. Modularity improves debugging and long-term maintenance.
3. Graceful degradation is a core system-quality attribute.

For hardware trap questions:
1. Reliability comes from controls, not expensive hardware alone.
2. Fixed camera mapping removed recurring operator confusion.
3. Noise-aware filtering and calibration make weight practical for checkout.

## 7. Follow-Up Drill Matrix (Team Exercise)

Round 1: One person answers primary, second person answers follow-up A, third person answers follow-up B.

Round 2: Rotate roles every five questions.

Round 3: Allow panel-style interruption after first sentence.

Scoring focus:
1. Accuracy under interruption.
2. Calm delivery.
3. Non-contradictory team answers.

## 8. Final Rehearsal Pledge

Before defense, each member should be able to answer:
1. Why offline-first.
2. Why AI is assistive not absolute.
3. How reliability is guaranteed during cloud or device problems.
4. What limitations remain and how they are mitigated.

If all four are delivered clearly, your panel performance will be strong and consistent.