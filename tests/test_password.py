from tool_h.services.password import assess_password

def test_password_assessment_does_not_return_secret()->None:
    secret="abc123"; result=assess_password(secret)
    assert result.length==len(secret) and result.score<4 and secret not in repr(result)

def test_empty_password_is_reported()->None:
    result=assess_password(""); assert result.score==0 and "Password is empty." in result.findings
