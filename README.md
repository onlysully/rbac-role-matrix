# rbac-role-matrix

A complete Role-Based Access Control (RBAC) design framework for a fictional 200-person retail operations organization — modeling 12 job functions, 40+ permission sets, SoD conflict detection, and a request fulfillment catalog.

Built to demonstrate practical IAM role design skills across RBAC modeling, Segregation of Duties enforcement, least-privilege policy documentation, and access request governance.

---

## What's Included

### Role Definitions (`matrix/roles.json`)
12 roles across Finance, HR, IT, Operations, and Procurement — each with:
- Permissions scoped to business function (least-privilege enforced)
- Risk classification (LOW / MEDIUM / HIGH / CRITICAL)
- Approval requirements
- Review cadence
- Justification requirements

### SoD Conflict Rules (`matrix/sod_rules.json`)
6 high-risk permission conflict rules covering:
- PO Create + PO Approve (procurement fraud)
- Invoice Create + Invoice Approve (AP fraud)
- Payroll Edit + Disbursement Initiate (payroll fraud)
- AD Domain Admin + Audit Log View (oversight conflict)
- Journal Post + Report Admin (ledger manipulation)
- Vendor Create + Invoice Approve (vendor fraud)

### Generated Outputs (`matrix/`)
| File | Description |
|---|---|
| `rbac_matrix.csv` | Full role × permission grid (12 roles × all permissions) |
| `sod_conflict_report.csv` | All SoD conflicts detected between role pairs with severity and remediation |
| `request_catalog.csv` | Access request fulfillment catalog with approval workflow and review cadence |

---

## Usage

```bash
git clone https://github.com/onlysully/rbac-role-matrix
cd rbac-role-matrix

# No dependencies — standard library only
python scripts/generate_matrix.py
```

Output:
```
RBAC Matrix Generator — 2025-07-15

  Roles loaded:     12
  SoD rules loaded: 6

  Written → matrix/rbac_matrix.csv  (12 rows)
  Written → matrix/sod_conflict_report.csv  (9 rows)

  ⚠  9 SoD conflict(s) detected between role pairs.
     [CRITICAL] Purchasing-Agent ↔ Procurement-Manager: PO Create + PO Approve
     [CRITICAL] Finance-AP-Clerk ↔ Finance-AP-Supervisor: Invoice Create + Invoice Approve
     ...

  Written → matrix/request_catalog.csv  (12 rows)
```

---

## Extending the Framework

**Add a new role** — edit `matrix/roles.json`:
```json
{
  "name": "Legal-Counsel",
  "department": "Legal",
  "description": "Contract review and legal document access",
  "risk_level": "HIGH",
  "approval_required": "General Counsel + IT Security",
  "review_cadence": "Quarterly",
  "justification_required": "Yes",
  "permissions": ["Legal.Contracts.View", "Legal.Contracts.Edit", "HR.Employee.View"]
}
```

**Add a SoD rule** — edit `matrix/sod_rules.json`:
```json
{
  "id": "SOD-007",
  "description": "Contract Edit + Payment Approve",
  "permission_a": "Legal.Contracts.Edit",
  "permission_b": "Finance.Disbursement.Initiate",
  "severity": "CRITICAL",
  "rationale": "Users who edit contracts and approve payments can create and pay fraudulent agreements.",
  "remediation": "Separate Legal and Finance disbursement roles across distinct individuals."
}
```

---

## IAM Concepts Demonstrated

- Role-Based Access Control (RBAC) design from scratch
- Least-privilege permission scoping by business function
- Segregation of Duties (SoD) conflict rule definition and detection
- Risk classification across LOW / MEDIUM / HIGH / CRITICAL tiers
- Access request fulfillment catalog with approval workflows
- Review cadence enforcement (Annual / Semi-Annual / Quarterly)
- Audit-ready role documentation

---

## Roadmap

- [ ] Web UI for browsing and filtering the role matrix
- [ ] SAP GRC-style conflict matrix export
- [ ] Role mining simulation — generate roles from a permission usage dataset
- [ ] Entitlement review workflow with certification status tracking
