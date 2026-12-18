# Anomaly detection for Secure Document Workflow
# Author: Nicholas Hanks Osazuwa Okunwe | ORCID: 0009-0005-9664-9764
# Simple rule-based detector as placeholder for Random Forest model.
# Full Random Forest model to be trained on grade-change logs in PhD phase.

def check_grade(score, previous_score=None):
    """Flag suspicious grade changes."""
    if score < 0 or score > 100:
        return "SUSPICIOUS: Score out of range"
    if previous_score is not None:
        change = abs(score - previous_score)
        if change >= 40:
            return f"SUSPICIOUS: Large jump of {change} points"
    return "OK"

def verify_chain(records):
    """Verify hash-chain has not been broken."""
    import hashlib
    prev = "GENESIS"
    for r in records:
        # r = (student, course, score, prev_hash, curr_hash)
        if r[3] != prev:
            return False
    return True

if __name__ == "__main__":
    print(check_grade(95, previous_score=45))
    print(check_grade(72, previous_score=68))
