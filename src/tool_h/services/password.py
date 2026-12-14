from __future__ import annotations
import math
import string
from dataclasses import dataclass

@dataclass(frozen=True)
class PasswordAssessment:
    score: int
    entropy_bits: float
    length: int
    findings: tuple[str, ...]

def assess_password(password: str) -> PasswordAssessment:
    if not isinstance(password, str): raise TypeError("password must be text")
    if not password: return PasswordAssessment(0, 0.0, 0, ("Password is empty.",))
    groups = ((string.ascii_lowercase,"Add lowercase letters."),(string.ascii_uppercase,"Add uppercase letters."),(string.digits,"Add digits."),(string.punctuation,"Add symbols."))
    alphabet, findings = 0, []
    for chars, advice in groups:
        if any(c in chars for c in password): alphabet += len(chars)
        else: findings.append(advice)
    entropy = len(password) * math.log2(max(alphabet, 1))
    score = sum((len(password)>=12, len(password)>=16, alphabet>=62, entropy>=60))
    if len(set(password)) <= max(2, len(password)//4):
        findings.append("Many repeated characters reduce effective strength.")
        score = min(score, 1)
    if len(password)<12: findings.append("Prefer a unique passphrase of at least 12 characters.")
    return PasswordAssessment(min(score,4), round(entropy,1), len(password), tuple(findings))
