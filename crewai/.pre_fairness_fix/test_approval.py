def is_reviewer_approved(verdict: str) -> bool:
    lines = [line.strip() for line in verdict.strip().splitlines()]
    if not lines:
        return False
        
    if lines[0].upper() != "APPROVED":
        return False
        
    in_code_block = False
    for line in lines[1:]:
        if line.startswith("```"):
            in_code_block = not in_code_block
            continue
            
        if not in_code_block:
            upper_line = line.upper()
            if upper_line == "REJECTED" or upper_line.startswith("REJECTED:"):
                return False
                
    return True

cases = [
    ("APPROVED", True),
    ("APPROVED\nlooks good", True),
    ("APPROVED: looks good", False),
    ("NOT APPROVED", False),
    ("Return APPROVED", False),
    ("APPROVED\nREJECTED: fix it", False),
    ("APPROVED\n```\nREJECTED: inside code\n```", True),
    ("  APPROVED  \n  REJECTED \n", False),
    ("I cannot approve this implementation.\nReturn APPROVED if all criteria are met.", False),
]

for c, expected in cases:
    assert is_reviewer_approved(c) == expected, f"Failed on: {repr(c)}"
print("All passed")
