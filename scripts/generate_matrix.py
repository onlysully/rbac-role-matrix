"""
rbac-role-matrix / scripts/generate_matrix.py
----------------------------------------------
Generates RBAC role matrix, SoD conflict report, and request
fulfillment catalog from the role definitions in matrix/roles.json.

Outputs:
    matrix/rbac_matrix.csv          — full role-to-permission mapping
    matrix/sod_conflict_report.csv  — all detected SoD violations by role pair
    matrix/request_catalog.csv      — fulfillment catalog for access requests

Usage:
    python scripts/generate_matrix.py
"""

import json, csv, os, itertools, datetime

ROLES_PATH   = "matrix/roles.json"
SOD_PATH     = "matrix/sod_rules.json"
OUTPUT_DIR   = "matrix"


def load_json(path):
    with open(path) as f:
        return json.load(f)


def generate_rbac_matrix(roles):
    """Build full role × permission matrix."""
    all_permissions = sorted({p for r in roles for p in r["permissions"]})
    rows = []
    for role in roles:
        row = {
            "Role":        role["name"],
            "Department":  role["department"],
            "Description": role["description"],
            "Risk Level":  role["risk_level"],
        }
        for perm in all_permissions:
            row[perm] = "✓" if perm in role["permissions"] else ""
        rows.append(row)
    return rows, all_permissions


def detect_sod_conflicts(roles, sod_rules):
    """Cross-reference every role pair against SoD rules."""
    conflicts = []
    role_map = {r["name"]: set(r["permissions"]) for r in roles}

    for rule in sod_rules:
        perm_a = set(rule["permission_a"]) if isinstance(rule["permission_a"], list) else {rule["permission_a"]}
        perm_b = set(rule["permission_b"]) if isinstance(rule["permission_b"], list) else {rule["permission_b"]}

        for role_a, role_b in itertools.combinations(role_map.keys(), 2):
            a_has = perm_a & role_map[role_a]
            b_has = perm_b & role_map[role_b]
            ab_has = perm_a & role_map[role_b]
            ba_has = perm_b & role_map[role_a]

            # Conflict: role_a has perm_a AND role_b has perm_b (or vice versa)
            if (a_has and b_has) or (ab_has and ba_has):
                conflicts.append({
                    "Rule ID":     rule["id"],
                    "Severity":    rule["severity"],
                    "Role A":      role_a,
                    "Role B":      role_b,
                    "Conflict":    rule["description"],
                    "Rationale":   rule["rationale"],
                    "Remediation": rule["remediation"],
                })

    return conflicts


def generate_catalog(roles):
    """Build request fulfillment catalog."""
    return [
        {
            "Role":              r["name"],
            "Department":        r["department"],
            "Business Purpose":  r["description"],
            "Risk Level":        r["risk_level"],
            "Approval Required": r["approval_required"],
            "Review Cadence":    r["review_cadence"],
            "Max Duration":      r.get("max_duration", "Permanent"),
            "Justification":     r.get("justification_required", "Yes"),
        }
        for r in roles
    ]


def write_csv(rows, path, fieldnames=None):
    if not rows:
        print(f"  [SKIP] No data for {path}")
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fields = fieldnames or list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"  Written → {path}  ({len(rows)} rows)")


def main():
    print(f"\nRBAC Matrix Generator — {datetime.date.today()}\n")

    data      = load_json(ROLES_PATH)
    roles     = data["roles"]
    sod_rules = load_json(SOD_PATH)["rules"]

    print(f"  Roles loaded:     {len(roles)}")
    print(f"  SoD rules loaded: {len(sod_rules)}\n")

    # 1. RBAC matrix
    matrix_rows, all_perms = generate_rbac_matrix(roles)
    fields = ["Role", "Department", "Description", "Risk Level"] + sorted(all_perms)
    write_csv(matrix_rows, f"{OUTPUT_DIR}/rbac_matrix.csv", fields)

    # 2. SoD conflict report
    conflicts = detect_sod_conflicts(roles, sod_rules)
    write_csv(conflicts, f"{OUTPUT_DIR}/sod_conflict_report.csv")
    if conflicts:
        print(f"\n  ⚠  {len(conflicts)} SoD conflict(s) detected between role pairs.")
        for c in conflicts:
            print(f"     [{c['Severity']}] {c['Role A']} ↔ {c['Role B']}: {c['Conflict']}")

    # 3. Request catalog
    catalog = generate_catalog(roles)
    write_csv(catalog, f"{OUTPUT_DIR}/request_catalog.csv")

    print("\nDone.\n")


if __name__ == "__main__":
    main()
