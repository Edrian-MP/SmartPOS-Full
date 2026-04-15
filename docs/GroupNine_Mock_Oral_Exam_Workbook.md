# Group Nine Mock Oral Exam Workbook

Version: Defense Rehearsal Companion
Purpose: Simulate panel questioning with structured practice rounds
How to use:
1. Read only Sections 1 to 8 first (questions only).
2. Attempt answers out loud with timer.
3. Open Section 9 only after practice for answer key.

## 1. Warm-Up Round (Foundations)

Q1. What is the one-sentence value proposition of SmartPOS?

Q2. What are the top three problems the project solves?

Q3. Why did the team choose offline-first architecture?

Q4. What are the major modules of the system?

Q5. Which component is the source of truth during checkout?

Q6. What is the role of the cloud in this architecture?

Q7. What does role-based access prevent?

Q8. Why is Price Inquiry a separate flow from checkout?

Q9. If internet is unavailable, what still works?

Q10. What is the fallback when AI is uncertain?

## 2. Architecture Round (System Thinking)

Q11. Explain end-to-end transaction flow from Add to Cart to Cloud Sync.

Q12. Why separate drivers, modules, and UI layers?

Q13. What risks appear if all logic is placed in one file?

Q14. Why is queue-based sync better than synchronous cloud writes?

Q15. What does eventual consistency mean in this project?

Q16. What can cause local and cloud totals to differ temporarily?

Q17. How can the system recover if the cloud endpoint is down for a day?

Q18. Why is the local receiver useful during demo and development?

Q19. How are reporting views different from raw event tables?

Q20. What does “operational continuity” mean in your design?

## 3. AI Round (Recognition Deep Dive)

Q21. What exactly makes recognition possible in this system?

Q22. Why use MobileNetV2 as feature extractor?

Q23. Why use KNN as classifier?

Q24. Why not train a full deep classifier end-to-end for every change?

Q25. How are candidate product regions extracted before classification?

Q26. How does confidence influence automatic lock decisions?

Q27. How does multi-frame or multi-camera voting improve reliability?

Q28. What are expected failure cases for recognition?

Q29. How do you mitigate visually similar produce classes?

Q30. What makes this AI approach practical for small retailers?

## 4. Hardware Round (Scale, Camera, Printer)

Q31. How is weight captured and stabilized for checkout?

Q32. Why does calibration matter?

Q33. What are tare and deadband, and why are they needed?

Q34. Why did camera positions change after reboot before the fix?

Q35. How is fixed camera tile order enforced now?

Q36. What should operator do if one camera feed fails?

Q37. Does checkout stop if printer disconnects?

Q38. What is the purpose of last receipt fallback text file?

Q39. How do you explain hardware noise to panel without sounding weak?

Q40. What makes this hardware stack affordable for deployment?

## 5. Data and Cloud Round (Reliability and Integrity)

Q41. What tables are central to local operation?

Q42. What table tracks cloud synchronization state?

Q43. How are failed sync attempts tracked?

Q44. What does Backfill Old Sales solve?

Q45. Why keep local backup JSONL on receiver side?

Q46. How do owner cloud reports become possible technically?

Q47. What are top report views and their business value?

Q48. How do you reassure panel about no data loss claim?

Q49. What proof points can you show live in app?

Q50. Which part of design gives the strongest reliability guarantee?

## 6. Adversarial Round (Hard Panel Simulation)

Q51. If AI is wrong, why should panel trust this system?

Q52. If cloud is delayed, are reports still valid?

Q53. Why did you not use a purely cloud-native POS?

Q54. Why is this not “just integration” work?

Q55. What if two team members give different architecture explanations?

Q56. What is your honest limitation statement?

Q57. If asked about ethics of AI recommendations, what do you say?

Q58. If asked about scaling to multiple branches, what is your plan?

Q59. If asked about security gaps, what is your balanced answer?

Q60. Why should this thesis pass beyond prototype level?

## 7. Rapid Fire Round (20-Second Answers)

Q61. Why offline-first?

Q62. Why queue sync?

Q63. Why role-based?

Q64. Why manual fallback?

Q65. Why Price Inquiry?

Q66. Why local DB?

Q67. Why Supabase views?

Q68. Why MobileNetV2 + KNN?

Q69. Why fixed camera mapping?

Q70. What is your strongest selling point?

## 8. Scoring Rubric for Team Rehearsal

Rate each answer from 1 to 5:
1. Technical correctness
2. Clarity and structure
3. Confidence and composure
4. Time discipline
5. Follow-up readiness

Suggested passing rehearsal target:
1. Average >= 4.0 on Warm-Up and Architecture rounds
2. Average >= 3.8 on AI and Adversarial rounds
3. No answer should score below 3 on correctness

## 9. Answer Key (Open After Practice)

### 9.1 Warm-Up Key

A1. SmartPOS is an offline-first produce POS with smart weighing, AI-assisted recognition, and cloud analytics.

A2.
1. Slow and error-prone manual produce checkout
2. Weak owner visibility
3. Operational disruption during unstable internet

A3. Checkout must continue even with poor internet, so local commit is prioritized.

A4.
1. UI layer
2. Drivers layer
3. Business modules
4. Data layer
5. Cloud sync layer

A5. Local SQLite commit.

A6. Cloud provides asynchronous reporting visibility and remote analytics.

A7. Unauthorized access to owner controls and sensitive operations.

A8. Inquiry should not alter official sales records.

A9. Login, selling, weighing, pricing, carting, checkout, and local storage all continue.

A10. Manual mode selection by seller.

### 9.2 Architecture Key

A11. Seller checkout saves local transaction, inserts sync payload to queue, background worker posts payload to endpoint, then marks synced or failed with retry count.

A12. Separation improves maintainability, safer debugging, and cleaner responsibilities.

A13. High coupling, difficult testing, fragile updates, and higher regression risk.

A14. Sync queue prevents network dependency from blocking checkout.

A15. Local and cloud can diverge briefly but reconcile through retries and backfill.

A16. Network outages, endpoint errors, or delayed retry schedules.

A17. Queue accumulates locally; when endpoint recovers, queued records are flushed.

A18. It provides controlled cloud API behavior during demos and local testing.

A19. Views are curated and aggregated for owner insights; raw tables are low-level event data.

A20. Store operations continue under partial system failures.

### 9.3 AI Key

A21. Candidate extraction + MobileNetV2 embeddings + KNN classification + confidence and vote logic.

A22. Efficient transfer-learning backbone with good feature quality on constrained hardware.

A23. KNN is simple, incremental, and practical for profile-based updates.

A24. Full retraining is slower and heavier for iterative operational updates.

A25. Image preprocessing and contour/mask filtering isolate probable object regions.

A26. Confidence thresholds gate lock and switching behavior.

A27. Voting reduces noise from single-frame mispredictions.

A28. Poor lighting, occlusions, similar produce, unusual angles.

A29. Use confidence gating, additional profiles, and manual confirmation.

A30. It balances practicality, speed, and maintainability.

### 9.4 Hardware Key

A31. Serial scale reads are stabilized with smoothing, thresholds, and tare logic.

A32. Calibration aligns raw sensor signal with real-world weight values.

A33. Tare resets baseline; deadband suppresses tiny jitter fluctuations.

A34. Linux device indexes can reorder on reboot if not pinned.

A35. Stable discovery plus explicit preferred source ordering in camera mapping.

A36. Continue with remaining feeds/manual mode and troubleshoot camera path in parallel.

A37. No, checkout still succeeds locally.

A38. Provides printable or reviewable fallback trace when printer path fails.

A39. Acknowledge noise as expected in physical sensors and show mitigation layers.

A40. Uses commodity camera/scale/printer stack and open-source software components.

### 9.5 Data and Cloud Key

A41. products, sales, users, and sync_queue.

A42. sync_queue.

A43. Failed status rows with incremented retry counters and last error text.

A44. Re-enqueue older local sales not yet represented in cloud.

A45. Adds secondary durability and forensic trace of received payloads.

A46. Structured sync events and SQL reporting views.

A47.
1. owner_history
2. owner_top_products_by_volume
3. owner_top_products_by_transactions
4. owner_daily_summary
5. owner_receipt_lines

A48. Show local DB records, queue counters, and successful retry behavior.

A49. Sync status panel, health endpoint, cloud reports, and local transaction history.

A50. Local-first transaction commit.

### 9.6 Adversarial Key

A51. AI is assistive with confidence checks and manual override, not blind automation.

A52. Yes, with eventual consistency caveat and clear sync status visibility.

A53. Cloud dependency risks checkout downtime in unstable networks.

A54. Integration itself is engineered with reliability controls, fallback design, and end-to-end operations.

A55. Use one shared architecture map and one-sentence core principle to align team responses.

A56. Recognition can still need manual support in challenging visual conditions.

A57. Human operator retains final decision; AI suggestions are advisory.

A58. Add branch identifiers, centralized reporting partitions, and governance policies.

A59. Current scope uses role gating and env hygiene; enterprise-grade IAM can be future work.

A60. It delivers full operational loop with resilience, not just a one-screen prototype.

### 9.7 Rapid Fire Key

A61. Checkout continuity.

A62. Non-blocking cloud reliability.

A63. Controlled permissions and workflow separation.

A64. Safety under uncertainty.

A65. Customer estimation without posting sale.

A66. Stable local operational truth.

A67. Reliable owner analytics.

A68. Practical incremental recognition strategy.

A69. Reboot-stable visual layout.

A70. Reliable operations with intelligent assistance.

## 10. Suggested Team Drill Schedule

Session 1 (45 minutes): Warm-Up + Architecture
1. 25 questions oral
2. 20 minutes review with answer key

Session 2 (60 minutes): AI + Hardware
1. Whiteboard plus verbal explanations
2. Stress test with follow-up “why” questions

Session 3 (60 minutes): Cloud + Adversarial
1. Simulated panel interrupts
2. Recovery and confidence coaching

Session 4 (30 minutes): Rapid Fire Final
1. 20-second answers only
2. Final calibration on clarity and confidence