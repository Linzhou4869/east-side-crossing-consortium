# SOP-QC-002: Corrective Action Ticket Procedures

**Document ID:** SOP-QC-002  
**Version:** 2.8  
**Effective Date:** 2026-02-01  
**Review Date:** 2026-08-01  
**Owner:** Quality Assurance Department

---

## 1. PURPOSE

This SOP defines the procedures for creating, tracking, and closing Corrective Action Tickets (CAT) in the Quality Management System (QMS).

## 2. SCOPE

Applies to all quality-related corrective actions across manufacturing operations.

## 3. TRIGGER CONDITIONS

A Corrective Action Ticket MUST be created when:

| Condition | Ticket Timeline | Priority |
|-----------|-----------------|----------|
| Defect rate > 2.00% at any station | Within 2 hours | HIGH |
| Defect rate > 3.00% at any station | IMMEDIATE | CRITICAL |
| Recurring defect (3+ shifts same issue) | Within 4 hours | HIGH |
| Customer complaint received | Within 1 hour | CRITICAL |
| Safety incident related to quality | IMMEDIATE | CRITICAL |
| Process deviation without approval | Within 2 hours | HIGH |

## 4. TICKET CREATION WORKFLOW

### 4.1 Required Information (All Fields Mandatory)

1. **Station ID** - Specific welding station identifier
2. **Defect Type** - From SOP-QC-001 classification
3. **Defect Rate** - Calculated percentage
4. **Units Affected** - Count of defective units
5. **Shift Information** - Date, shift, supervisor name
6. **Issue Description** - Detailed description of the defect
7. **Initial Containment** - Immediate actions taken
8. **Root Cause Status** - Not started / In progress / Completed
9. **Assigned To** - Engineer or technician responsible
10. **Target Resolution Date** - Based on priority level

### 4.2 Prohibited Practices

**Section 4.2.1:** The following are **Quality Violations**:
- ❌ Logging "RCA initiated" without actual ticket creation
- ❌ Documenting issues in shift logs without CAT reference
- ❌ Delaying ticket creation beyond specified timelines
- ❌ Closing tickets without verification of effectiveness
- ❌ Implementing process changes without QA approval (see Section 4.2.2)

**Section 4.2.2:** Unauthorized Process Changes
Any change to welding parameters, electrode types, or procedures WITHOUT QA approval and documented CAT is a **Level 3 Quality Violation**.

## 5. ROOT CAUSE ANALYSIS REQUIREMENTS

### 5.1 Minimum RCA Components

All root cause analyses must include:
- [ ] 5-Why analysis or Fishbone diagram
- [ ] Data supporting the identified root cause
- [ ] Verification that root cause explains all symptoms
- [ ] Corrective action linked directly to root cause
- [ ] Prevention mechanism for recurrence

### 5.2 RCA Completion Criteria

RCA is considered complete when:
1. Root cause is identified and verified
2. Corrective action is implemented
3. Effectiveness is verified (defect rate returns to GREEN)
4. Prevention mechanism is documented
5. Lessons learned are shared across relevant stations

## 6. ESCALATION MATRIX

| Time Without Ticket | Escalation Path |
|---------------------|-----------------|
| 2 hours overdue | Shift Supervisor → QA Manager |
| 4 hours overdue | QA Manager → Plant Manager |
| 8 hours overdue | Plant Manager → Director of Quality |
| 24 hours overdue | Director of Quality → VP Operations |

## 7. AUDIT REQUIREMENTS

- Weekly audit of all open CATs by QA Manager
- Monthly compliance report to Quality Council
- Quarterly review of recurring defect patterns

---

**Approved By:** Director of Quality  
**Signature:** _Digital Signature on File_  
**Last Updated:** 2026-02-01
