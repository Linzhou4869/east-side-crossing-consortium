# SOP-QC-003: Shift Handover Quality Documentation

**Document ID:** SOP-QC-003  
**Version:** 2.1  
**Effective Date:** 2026-01-20  
**Review Date:** 2026-07-20  
**Owner:** Operations Department

---

## 1. PURPOSE

This SOP defines the mandatory documentation requirements for shift handovers, ensuring continuity of quality monitoring and corrective action tracking.

## 2. SCOPE

Applies to all shift supervisors and operators in welding operations.

## 3. MANDATORY HANDOVER ELEMENTS

### 3.1 Required Station Data (Per Station)

Every shift handover log MUST include:
- [ ] Units produced
- [ ] Defect count
- [ ] Calculated defect rate (%)
- [ ] Operational status
- [ ] Any issues encountered
- [ ] Corrective Action Ticket number (or "N/A" if none, "NONE" if required but missing)

### 3.2 Defect Rate Documentation Rules

| Defect Rate | Documentation Requirement |
|-------------|---------------------------|
| ≤ 1.50% | Standard handover entry |
| 1.51% - 2.00% | Standard entry + supervisor note on monitoring plan |
| 2.01% - 3.00% | **CAT number REQUIRED** + detailed issue description |
| > 3.00% | **CAT number REQUIRED** + escalation note + engineering contact |

### 3.3 Prohibited Handover Practices

**Section 3.3.1:** The following entries are **NON-COMPLIANT**:
- ❌ "Root cause investigation pending" without CAT number
- ❌ "RCA initiated but not documented" 
- ❌ "Under investigation" without ticket reference
- ❌ Any defect >2% with "Corrective Action Ticket: NONE"
- ❌ Any defect >2% with "Corrective Action Ticket: N/A"

**Section 3.3.2:** Acceptable Alternatives
When a CAT exists, use format: `CAT-YYYY-MMDD-XXX`
When no CAT is required (defect ≤2%), use: `N/A`

## 4. HANDOVER VERIFICATION CHECKLIST

### 4.1 Outgoing Supervisor Responsibilities

Before completing handover log:
- [ ] Verify all defect rates are calculated correctly
- [ ] Confirm CATs are logged for all defects >2%
- [ ] Document all ongoing investigations with ticket numbers
- [ ] Note any stations requiring immediate attention
- [ ] Sign and timestamp the handover log

### 4.2 Incoming Supervisor Responsibilities

Before accepting shift:
- [ ] Review all stations with defect rates >1.5%
- [ ] Verify CAT numbers for all orange/red threshold stations
- [ ] Confirm understanding of all ongoing issues
- [ ] Sign and timestamp acceptance of handover
- [ ] Escalate any missing CATs to QA immediately

## 5. RECURRING ISSUE PROTOCOL

### 5.1 Definition of Recurring Issue

A recurring issue is defined as:
- Same defect type at same station for 2+ consecutive shifts, OR
- Same defect type at 3+ different stations within 24 hours

### 5.2 Recurring Issue Actions

When recurring issue is identified:
1. Flag in handover notes with [RECURRING] tag
2. Ensure CAT references previous related tickets
3. Notify QA Manager for pattern analysis
4. Consider temporary production halt if defect rate >3%

## 6. HANDOVER LOG RETENTION

- Digital copies retained for 2 years
- Accessible for quality audits
- Searchable by station, date, defect type, and CAT number

---

**Approved By:** VP Operations  
**Signature:** _Digital Signature on File_  
**Last Updated:** 2026-01-20
