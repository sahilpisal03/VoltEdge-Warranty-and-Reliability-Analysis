# VoltEdge 8D Problem-Solving Case Study
## Contact Overheating — Hypothetical Investigation and Corrective-Action Plan

**Document type:** 8D problem-solving case study  
**Project:** VoltEdge Reliability Intelligence Platform  
**Status:** Training case study — closure criteria defined; effectiveness not yet demonstrated  
**Data context:** Synthetic portfolio dataset  
**Version:** 1.0  
**Date:** 01 January 2027

---

## 1. Purpose and important scope note

This document records the guided 8D exercise completed for the VoltEdge reliability project. It demonstrates how an 8D team could investigate a recurring contact-overheating problem, identify and verify a root cause, select corrective actions, and prevent recurrence.

**This is a hypothetical investigation scenario, not a verified engineering finding.** The VoltEdge dataset is synthetic. It records 287 contact-overheating failure events, making this the most frequently recorded failure category in the dataset. That count alone does not establish a physical root cause.

The supplier comparisons, batch investigation, torque observations, sample inspection results, and process-compliance figures discussed during the exercise were illustrative teaching examples. They are not measurements from the VoltEdge source data. The dataset has not established that a particular supplier, batch, or tightening-torque condition caused contact overheating.

Before applying this case study to a real product or manufacturing process, an authorised engineering team would need to collect and verify actual production, inspection, laboratory, and field evidence. All electrical testing and product-safety decisions must follow applicable standards, manufacturer requirements, and approved procedures.

## 2. Problem-solving summary

The exercise explored the following potential cause-and-effect chain:

**Inconsistent terminal tightening torque → potentially loose terminal connection → increased contact resistance → localised heating → contact overheating.**

This is a technically plausible hypothesis, not a proven causal chain in the VoltEdge dataset. Other causes may also contribute to contact overheating, including component/material variation, contamination, damaged contact surfaces, unsuitable operating conditions, or other design and manufacturing factors.

The proposed permanent corrective action was to introduce calibrated torque-controlled tools with recorded tightening values. The D7 prevention plan institutionalises this process through controlled procedures, training, calibration, monitoring, and audits.

---

# 3. Eight Disciplines

## D0 — Plan and prepare

### Objective
Recognise the potential problem, assess urgency, and prepare the team and resources required for a structured investigation.

### Case-study context
Contact overheating is the most frequently recorded failure category in the synthetic VoltEdge dataset, with 287 recorded events.

### Initial preparation
- Confirm the scope and definition of a contact-overheating event.
- Check data completeness, duplicate records, and event classification.
- Identify affected product families, models, batches, production periods, and operating conditions where the relevant fields and evidence are available.
- Establish an investigation team spanning quality, manufacturing, design, supplier quality, and field-service expertise.
- Determine whether immediate product-safety escalation or containment is required.

### D0 output
A scoped investigation with an assigned team, an agreed problem definition, and a documented safety/escalation assessment.

---

## D1 — Establish the team

### Objective
Bring together people with the authority and expertise to investigate the issue and implement corrective actions.

### Proposed team roles

| Role | Responsibility |
|---|---|
| 8D leader | Coordinates the investigation, milestones, and decisions |
| Quality engineer | Leads defect analysis, inspection, and verification |
| Manufacturing engineer | Reviews assembly methods, process controls, and tooling |
| Design engineer | Assesses terminal and contact design requirements |
| Supplier-quality representative | Reviews supplier and incoming-material evidence |
| Field-service representative | Provides warranty and field-failure evidence |
| Production supervisor | Supports implementation, operator training, and compliance |

### D1 output
A cross-functional team with defined responsibilities and decision-making authority.

---

## D2 — Describe the problem

### Objective
Describe the problem using facts and measurable evidence rather than assumptions about its cause.

### Initial problem statement
The synthetic VoltEdge dataset contains 287 recorded contact-overheating failure events. The investigation will determine whether the events are concentrated in particular products, batches, production periods, or operating conditions and whether a repeatable manufacturing or design-related cause can be demonstrated.

### 5W2H framing

| Question | Investigation framing |
|---|---|
| What? | Recorded contact-overheating failures |
| Where? | Determine affected products, locations, and process stages from verified records |
| When? | Establish event dates and any production-period patterns |
| Who? | Identify affected customers, operators, suppliers, and teams only where supported by records |
| Why? | Unknown at the start; must be established through evidence |
| How? | Review field reports, inspect components, and assess relevant process records |
| How many? | 287 recorded events in the synthetic dataset; validate the count and denominator before rate comparisons |

### Important analytical caution
Raw failure counts should not be compared without considering the population at risk and exposure. Product or batch comparisons should use appropriate denominators and should flag small samples. A higher count does not necessarily mean a higher failure risk.

### D2 output
A measurable problem statement and a documented evidence-collection plan.

---

## D3 — Develop and implement interim containment actions

### Objective
Protect customers and prevent further exposure while the root cause is being investigated.

### Potential containment actions
Subject to an authorised safety and quality risk assessment:

- Identify potentially affected product lots or batches.
- Place unverified affected stock on hold where justified.
- Apply enhanced inspection to relevant products or assembly operations.
- Review open warranty cases and field reports for common symptoms.
- Escalate any credible product-safety risk through the organisation's established safety process.
- Record containment scope, owner, start date, results, and release criteria.

### Safety note
Containment, inspection, testing, product holds, customer communications, and field actions must be approved by the responsible engineering and product-safety authorities. This case study does not prescribe an electrical test method or authorise field intervention.

### D3 output
Documented interim controls, with traceability and clear criteria for lifting containment.

---

## D4 — Identify and verify root causes and escape points

### Objective
Identify the verified cause of the problem and determine why existing controls did not prevent or detect it.

### Investigation hypothesis explored
The exercise considered whether inconsistent tightening torque could lead to a loose terminal connection and increased contact resistance, resulting in localised heating.

### Evidence needed to verify the hypothesis
- Compare failed and non-failed components using a controlled, representative inspection plan.
- Review actual tightening specifications and approved assembly instructions.
- Examine available torque records and tool-calibration records.
- Measure relevant electrical characteristics using approved engineering procedures.
- Inspect terminal and contact condition for damage, contamination, or other abnormalities.
- Review production, supplier, and batch records where traceability permits.
- Assess alternative explanations and possible interacting causes.
- Repeat or independently verify measurements where appropriate.

### Occurrence root cause versus escape point

| Area | Question to answer |
|---|---|
| Occurrence root cause | What physical or process condition actually created the overheating defect? |
| Escape point | Why did the manufacturing or quality system fail to prevent or detect the condition before the product reached the next stage or customer? |

### D4 conclusion for this case study
**Root cause remains a hypothesis until verified with real evidence.** Inconsistent tightening torque was selected as the investigation direction for the learning exercise; it must not be reported as an established VoltEdge dataset finding.

### D4 output
A verified occurrence root cause and escape point, supported by documented evidence. If evidence does not support the initial hypothesis, revise the investigation rather than forcing the conclusion.

---

## D5 — Choose and verify permanent corrective actions

### Objective
Select corrective actions that address the verified root cause and confirm, before full implementation, that they are technically appropriate and practical.

### Proposed permanent corrective action
Introduce calibrated torque-controlled tools with recorded tightening values at the relevant assembly operation.

### Supporting controls
- Define the approved torque specification from the applicable engineering authority and product requirements.
- Configure tools to the approved specification.
- Record tightening values against the appropriate unit, assembly, or traceability identifier.
- Define how out-of-range values are flagged and how affected assemblies are handled.
- Establish tool-calibration and maintenance requirements.
- Update the assembly work instructions and train affected operators.

### Verification before full rollout
A controlled pilot should confirm that the tooling and recording method work as intended, that the process can reliably meet the approved specification, and that the control does not introduce new quality or safety risks.

### D5 output
An approved corrective-action plan with owners, milestones, verification evidence, and implementation criteria.

---

## D6 — Implement and validate permanent corrective actions

### Objective
Implement the selected corrective action and verify both process performance and actual problem reduction.

### Illustrative teaching scenario
The exercise considered the following hypothetical results:

- Torque compliance improved from 85% to 99%.
- Contact resistance measurements were within specification.
- Warranty overheating failures had not yet decreased.

**These figures are illustrative only and are not actual VoltEdge measurements.**

### Decision taken
Continue monitoring field failures and investigate whether other contributing causes remain. Do not declare the corrective action fully effective solely because process compliance and contact-resistance results improved.

### Why this decision matters
A process metric can show that the new method is being followed. A technical measurement can show that a measured characteristic is within specification. Neither, on its own, proves that the customer-facing failure has been eliminated.

Field failures may also take time to emerge, and other causes may remain. The team should define a suitable monitoring period, sufficient product exposure, and acceptance criteria before assessing sustained effectiveness.

### Proposed validation measures

| Metric | Purpose |
|---|---|
| Torque compliance | Measures adherence to the approved tightening process |
| Out-of-spec torque rate | Measures how often tightening falls outside the approved limits |
| Tool calibration status | Confirms tools remain within calibration requirements |
| Contact resistance | Checks the relevant electrical characteristic against specification |
| Temperature rise | Evaluates thermal performance under an approved test protocol |
| Repeat overheating failure rate | Assesses whether the customer-facing problem is declining |

### D6 output
Implementation records and an effectiveness review based on defined acceptance criteria, adequate exposure, and verified evidence.

---

## D7 — Prevent recurrence

### Objective
Make the corrective action part of the controlled operating system so that the improvement is maintained despite changes in personnel, suppliers, or production conditions.

### Decision taken
Update the manufacturing SOP and control plan, including approved torque specifications and mandatory recorded checks.

### Prevention actions
1. Update the manufacturing SOP and relevant work instructions.
2. Include the approved torque specification and its source of authority.
3. Make torque-value recording mandatory at the relevant assembly stage.
4. Define acceptable limits, out-of-range handling, and escalation requirements.
5. Establish torque-tool calibration, maintenance, and replacement controls.
6. Train operators, supervisors, and relevant quality personnel on the revised process.
7. Add periodic process audits to verify that the controls are followed.
8. Review the control plan and relevant PFMEA entries, where applicable, following the verified root cause and corrective-action evidence.
9. Retain traceable records so that process compliance can be reviewed over time.

### D7 rationale
The SOP defines the required method. The control plan defines how the process is controlled and monitored. Training supports consistent execution, while calibration and audits help ensure that the controls remain reliable.

These actions institutionalise the improvement; they do not replace the need to verify that the original root cause was correctly identified.

### D7 output
Approved and released process documentation, trained personnel, active controls, and a recurrence-prevention audit plan.

---

## D8 — Recognise the team and formally close the 8D

### Objective
Recognise the team's contribution, capture lessons learned, and close the 8D only after the required evidence and approvals are complete.

### Closure checklist

| Closure requirement | Evidence required | Status in this case study |
|---|---|---|
| Problem clearly defined | Approved D2 problem statement and supporting data | Documented as a training scenario |
| Containment completed | Containment records and authorised release decision | To be completed in a real investigation |
| Root cause verified | Inspection, test, process, and analysis evidence | Not established by the synthetic dataset |
| Escape point addressed | Evidence that the relevant detection/control gap is corrected | Proposed; requires verification |
| Permanent action implemented | Tooling, process, and implementation records | Proposed |
| Effectiveness demonstrated | Defined metrics, sufficient exposure, and sustained results | Not demonstrated |
| Recurrence prevention established | Revised SOP, control plan, calibration, training, and audits | Proposed |
| Lessons learned captured | Final 8D record and updates to relevant systems | Documented here as a learning exercise |
| Team recognised | Team acknowledgement and communication | Recommended at formal closure |

### Formal closure decision
For this portfolio case study, the 8D learning exercise is documented and the proposed actions are recorded. However, **a real-world 8D should not be marked technically closed as an effective corrective action until the root cause is verified and effectiveness criteria are met.**

The team should formally recognise contributors, communicate the lessons learned, archive the evidence, and obtain the required quality/engineering approval before closure.

### D8 output
A complete, approved 8D record, captured lessons learned, and team recognition.

---

# 4. Consolidated action register

| ID | Action | Discipline | Evidence / completion criterion |
|---|---|---|---|
| A01 | Validate the contact-overheating problem definition and dataset records | D2 | Reconciled event definition, counts, and denominators |
| A02 | Assess and implement authorised interim containment if required | D3 | Approved containment record and release criteria |
| A03 | Verify the proposed torque-related cause and escape point | D4 | Repeatable engineering evidence supporting or rejecting the hypothesis |
| A04 | Pilot calibrated torque-controlled tools with recorded values | D5 | Approved pilot results and engineering sign-off |
| A05 | Implement the permanent corrective action | D6 | Implementation and process-validation records |
| A06 | Monitor process and field-effectiveness metrics | D6 | Results meet predefined criteria over sufficient exposure |
| A07 | Update SOP, control plan, calibration, and audit requirements | D7 | Approved controlled documents and active controls |
| A08 | Train affected personnel | D7 | Training completion and competency records |
| A09 | Capture lessons learned and recognise the team | D8 | Final review, communication, and approval records |

---

# 5. Key lessons from the exercise

1. **Start with evidence, not a preferred explanation.** A frequent failure category identifies an investigation priority, not a root cause.
2. **Use rates and denominators.** Raw counts can mislead when product populations or exposure differ.
3. **Separate occurrence and escape causes.** Fixing the physical defect and fixing the control-system gap are related but distinct tasks.
4. **Distinguish process compliance from field effectiveness.** Better adherence to a process does not automatically prove that failures have declined.
5. **Validate corrective actions.** A plausible action should be piloted and checked against approved technical requirements.
6. **Prevent recurrence through systems.** Procedures, control plans, training, calibration, traceability, and audits make improvements sustainable.
7. **Close only with evidence.** A completed action list is not the same as a verified effective corrective action.

---

# 6. Final case-study conclusion

The exercise selected calibrated torque-controlled tools with recorded tightening values as the proposed permanent corrective action for a hypothetical torque-related contact-overheating mechanism. It then extended the action into a recurrence-prevention system through revised manufacturing procedures, control-plan requirements, calibration, training, and audits.

The D6 decision deliberately withheld a claim of success because the illustrative process improvements had not yet been matched by a reduction in field failures. This is the correct distinction between implementing a corrective action and proving that it works.

**Final status:** 8D case study documented. Root cause verification and corrective-action effectiveness remain open requirements for any real-world technical closure.

---

## Appendix A — Evidence classification

| Information | Classification |
|---|---|
| 287 recorded contact-overheating events | Figure from the synthetic VoltEdge dataset |
| Product/batch stratification as an investigation direction | Proposed analytical approach |
| Supplier comparisons and supplier labels used in discussion | Hypothetical teaching examples |
| Loose-terminal inspection examples | Hypothetical teaching examples |
| Inconsistent tightening torque as a cause | Unverified investigation hypothesis |
| Torque compliance changing from 85% to 99% | Hypothetical teaching figures |
| Contact resistance within specification | Hypothetical teaching result |
| Calibrated torque-controlled tools | Proposed corrective action |
| Revised SOP and control plan | Proposed recurrence-prevention action |

## Appendix B — Approval record template

Complete this section only when an authorised team conducts and approves a real investigation.

| Approval | Name / role | Date | Signature / reference |
|---|---|---|---|
| 8D leader |  |  |  |
| Quality representative |  |  |  |
| Manufacturing engineering |  |  |  |
| Design / product engineering |  |  |  |
| Product-safety authority, if required |  |  |  |

**Document control:** Retain this case study as a learning and portfolio artefact. Do not represent it as a completed real-world corrective-action investigation or as evidence that torque caused the synthetic dataset's contact-overheating events.
