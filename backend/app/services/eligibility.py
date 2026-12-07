from typing import Dict, Any, List, Optional


def evaluate_student_eligibility(
    student_profile: Optional[Dict[str, Any]],
    job_doc: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Evaluate whether a student satisfies a job drive's academic eligibility criteria.

    Returns:
        {"eligible": bool, "reasons": List[str]}
    """
    profile = student_profile or {}
    eligibility = (job_doc or {}).get("eligibility_criteria") or {}
    reasons: List[str] = []

    min_cgpa = eligibility.get("min_cgpa")
    if min_cgpa is not None:
        cgpa = profile.get("cgpa")
        if cgpa is None:
            reasons.append("Academic profile incomplete: CGPA required")
        else:
            try:
                if float(cgpa) < float(min_cgpa):
                    reasons.append(
                        f"CGPA {float(cgpa):.2f} is below minimum required {float(min_cgpa):.2f}"
                    )
            except (TypeError, ValueError):
                reasons.append("Academic profile incomplete: CGPA required")

    min_tenth = eligibility.get("min_tenth_pct")
    if min_tenth is not None:
        tenth = profile.get("tenth_pct")
        if tenth is None:
            reasons.append("Academic profile incomplete: 10th percentage required")
        else:
            try:
                if float(tenth) < float(min_tenth):
                    reasons.append(
                        f"10th percentage {float(tenth):.1f}% is below minimum required {float(min_tenth):.1f}%"
                    )
            except (TypeError, ValueError):
                reasons.append("Academic profile incomplete: 10th percentage required")

    min_twelfth = eligibility.get("min_twelfth_pct")
    if min_twelfth is not None:
        twelfth = profile.get("twelfth_pct")
        if twelfth is None:
            reasons.append("Academic profile incomplete: 12th percentage required")
        else:
            try:
                if float(twelfth) < float(min_twelfth):
                    reasons.append(
                        f"12th percentage {float(twelfth):.1f}% is below minimum required {float(min_twelfth):.1f}%"
                    )
            except (TypeError, ValueError):
                reasons.append("Academic profile incomplete: 12th percentage required")

    allowed_branches = eligibility.get("allowed_branches")
    if allowed_branches:
        normalized_allowed = [
            str(b).strip().upper()
            for b in allowed_branches
            if b is not None and str(b).strip()
        ]
        if normalized_allowed:
            branch = profile.get("branch")
            if branch is None or not str(branch).strip():
                reasons.append("Academic profile incomplete: Branch required")
            elif str(branch).strip().upper() not in normalized_allowed:
                reasons.append(
                    f"Branch '{branch}' is not in allowed branches ({', '.join(allowed_branches)})"
                )

    max_backlogs = eligibility.get("max_backlogs")
    if max_backlogs is not None:
        raw_backlogs = profile.get("active_backlogs")
        backlogs = 0 if raw_backlogs is None else int(raw_backlogs)
        if backlogs > int(max_backlogs):
            reasons.append(
                f"Active backlogs ({backlogs}) exceed maximum allowed ({int(max_backlogs)})"
            )

    return {
        "eligible": len(reasons) == 0,
        "reasons": reasons,
    }
