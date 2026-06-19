SAMPLE_CLIENT_ID = "anderson-001"

SAMPLE_CLIENT = {
    "profile": {
        "id": SAMPLE_CLIENT_ID,
        "name": "James & Sarah Anderson",
        "spouse_name": "Sarah Anderson",
        "dob": "1968-03-15",
        "age": 58,
        "ssn_last4": "4821",
        "monthly_salary": 45000,
        "expense_budget": 28000,
        "has_retirement": True,
        "has_non_retirement": True,
        "has_joint": True,
        "has_trust": True,
    },
    "balances": {
        "spouse1_ira": 850000,
        "spouse1_roth": 320000,
        "spouse2_ira": 620000,
        "spouse2_roth": 180000,
        "brokerage": 450000,
        "joint_account": 125000,
        "trust_balance": 2100000,
        "home_value": 1850000,
        "mortgage": 420000,
        "other_liabilities": 85000,
        "other_inflow": 5000,
        "other_outflow": 2000,
    },
}


def seed_sample_client(clients: dict) -> None:
    if SAMPLE_CLIENT_ID not in clients:
        clients[SAMPLE_CLIENT_ID] = SAMPLE_CLIENT
