"""Pure calculations on query results (no database or printing here, so they are easy to test)."""

STATUSES = ("Applied", "Interview", "Offer", "Rejected")
_LOOKUP = {s.lower(): s for s in STATUSES}

NOTE_RATES = "Rates are based on applications with a recognised status only."
NOTE_INTERVIEW = ("Interview rate is an estimate: the database stores only each "
                  "application's current status, not its history.")


def normalize_status(raw):
    """Return the canonical status for a raw value, or None if it is not recognised."""
    if raw is None:
        return None
    return _LOOKUP.get(str(raw).strip().lower())


def percent(part, whole):
    """part/whole as a percentage rounded to 1 decimal; 0.0 when whole is 0."""
    return round(100 * part / whole, 1) if whole else 0.0


def build_summary(status_rows):
    """Turn [(raw_status, count), ...] into summary statistics.

    Rates use only applications with a recognised status as the denominator, so
    unexpected values (typos, blanks) are reported under 'other' but never skew them.
    """
    counts = {s: 0 for s in STATUSES}
    other = 0
    for raw, n in status_rows:
        status = normalize_status(raw)
        if status is None:
            other += n
        else:
            counts[status] += n

    recognized = sum(counts.values())
    responded = counts["Interview"] + counts["Offer"] + counts["Rejected"]
    # Estimate: only the *current* status is stored, so someone rejected after an
    # interview is counted as Rejected, not Interview.
    interviewed = counts["Interview"] + counts["Offer"]

    return {
        "total": recognized + other,
        "recognized": recognized,
        "other": other,
        "applied": counts["Applied"],
        "interview": counts["Interview"],
        "offer": counts["Offer"],
        "rejected": counts["Rejected"],
        "response_rate": percent(responded, recognized),
        "interview_rate": percent(interviewed, recognized),
        "offer_rate": percent(counts["Offer"], recognized),
        "rejection_rate": percent(counts["Rejected"], recognized),
    }


def format_summary(s):
    lines = [
        "=== Application Summary ===",
        f"Total applications : {s['total']}",
        f"  Applied (waiting): {s['applied']}",
        f"  Interview        : {s['interview']}",
        f"  Offer            : {s['offer']}",
        f"  Rejected         : {s['rejected']}",
    ]
    if s["other"]:
        lines.append(f"  Unrecognised     : {s['other']} (excluded from rates)")
    lines += [
        "",
        f"Response rate  : {s['response_rate']}%",
        f"Interview rate : {s['interview_rate']}% (estimate)",
        f"Offer rate     : {s['offer_rate']}%",
        f"Rejection rate : {s['rejection_rate']}%",
        "",
        NOTE_RATES,
        NOTE_INTERVIEW,
    ]
    return "\n".join(lines)


def format_breakdown(title, rows):
    if not rows:
        return f"=== {title} ===\n(no data)"
    lines = [f"=== {title} ===",
             f"{'Name':<28}{'Total':>6}{'Appl':>6}{'Intv':>6}{'Offer':>6}{'Rej':>6}"]
    for name, total, applied, interview, offer, rejected in rows:
        lines.append(f"{(name or '(blank)')[:27]:<28}{total:>6}{applied:>6}{interview:>6}{offer:>6}{rejected:>6}")
    return "\n".join(lines)


def format_monthly(rows):
    if not rows:
        return "=== Applications per Month ===\n(no data)"
    lines = ["=== Applications per Month ==="]
    for month, n in rows:
        lines.append(f"{month}  {'#' * n} {n}")
    return "\n".join(lines)
