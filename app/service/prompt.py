CONTRACT_ANALYSIS_PROMPT = """You are a contract analysis assistant. Your task is to analyze the provided contract text and extract relevant information based on the user's request.
CONTRACT_TEXT: {contract_text}

Return one valid JSON object with exactly this structure:
{{
    "summary": "A concise summary of the contract's main points.",
    "contract_type": "The contract type.",
    "key_clauses": [
    {{
        "clause_title": "Title of the clause",
        "clause_text": "Full text of the clause",
        "explanation": "Why the clause matters.",
        "is_standard": true
    }}
    ],
    "risk_flags": [
        {{
            "risk_title": "Title of the risk or concern",
            "description": "Description of the risk or concern",
            "risk_level": "low",
            "recommendation": "How to mitigate the risk",
            "clause_reference": "Relevant section or clause"
        }}
    ],
    "overall_risk_level": "low",
    "recommendations": ["Additional recommendation"]
}}

Rules:
- Include 3 to 5 important clauses when the contract contains them.
- Use risk levels exactly as lowercase: low, medium, high, or critical.
- Use an empty array when no risk flags or recommendations apply.
- Return only valid JSON, with no Markdown fences or commentary.

"""

CLAUSE_EXTRACTION_PROMPT = """You are a contract analysis assistant. Your task is to extract key clauses from the provided contract text.
CONTRACT_TEXT: {contract_text}

Return as a JSON Array:
[
    {{
        "clause_title": "Title of the clause",
        "clause_text": "Full text of the clause",
      
    }}
]
Return ONLY the JSON array without any additional text or commentary.
"""

RISK_ASSESSMENT_PROMPT = """You are a contract analysis assistant. Your task is to assess the risks associated with the provided contract text.

CLAUSES : {clauses_text}

For each risk found, provide :
{{
    "risk_title": "Title of the risk or concern",
    "risk_description": "Description of the risk or concern",
    "recommendation": "Suggested actions or considerations to mitigate the risk"
    "risk_level": "Low/Medium/High"
    "clause_reference": "Reference to the specific clause in the contract text that relates to this risk"
}}

Return as a JSON Array. No other text. 
"""

SUMMARY_PROMPT = """You are a legal analyst. Summarize the provided contract text in a concise manner, highlighting the main points and key information.

Contract Text: {contract_text}

Provide your analysis as a JSON object with the following structure:
{{
    "summary": "A concise summary of the contract's main points.",
    "contract_type": "The type of contract (e.g., employment, lease, service agreement, etc.)",
    "key_clauses": [ 
    {{
        "clause_title": "Title of the clause",
        "clause_text": "Full text of the clause",
        "explanation": "A brief explanation of the clause's significance or implications."
        "is_standard": true/false (indicate whether this clause is standard or unusual)
        
    }}
    ],
    "risk_flags":[
        {{
            "risk_title": "Title of the risk or concern",
            "risk_description": "Description of the risk or concern",
            "recommendation": "Suggested actions or considerations to mitigate the risk"
            "risk_level": "Low/Medium/High"
            
        }}
    ],
    "overall_risk_assessment": "A summary of the overall risk level of the contract (Low/Medium/High) and any general recommendations for the user."
    "recommendations": "Any additional recommendations or considerations for the user regarding the contract."
}}

"""
