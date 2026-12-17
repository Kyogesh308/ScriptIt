from __future__ import annotations

TSI_ERRORS: dict[str, dict[str, object]] = {
    "E-ING-001": {"meaning": "Unreadable file", "blocking": True},
    "E-ING-002": {"meaning": "Unsupported format", "blocking": True},
    "E-ING-003": {"meaning": "Scanned PDF / no text layer", "blocking": True},
    "E-ING-004": {"meaning": "Encrypted PDF", "blocking": True},
    "E-ING-005": {"meaning": "Empty after extraction", "blocking": True},
    "E-STR-001": {"meaning": "No scene headings found", "blocking": True},
    "E-INT-SCENECOUNT": {"meaning": "Emitted scenes != source scenes", "blocking": True},
    "E-INT-ROUNDTRIP": {"meaning": "Tokenize-back mismatch", "blocking": True},
    "E-INT-EMPTY": {"meaning": "Zero scenes / elements compiled", "blocking": True},
    "E-INT-FIDELITY": {"meaning": "Source text not preserved", "blocking": True},
    "E-INT-PARTITION": {"meaning": "Model partition invalid after retries", "blocking": False},
    "E-LLM-001": {"meaning": "Provider unreachable / model missing", "blocking": True},
    "E-LLM-002": {"meaning": "Consent / API key missing for cloud", "blocking": True},
}
