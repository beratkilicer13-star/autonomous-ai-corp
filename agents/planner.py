"""A transparent, zero-cost planning engine for the starter prototype.

This is rule-based (not an LLM). It prioritizes safe, useful next steps
without spending money or taking actions outside the repository.
"""

TASKS = [
    {
        "title": "Hedef müşteriyi ve problemini doğrula",
        "reason": "Ürün geliştirmeden önce gerçek bir ihtiyaç olup olmadığını öğren.",
        "priority": 5,
        "risk": "low",
    },
    {
        "title": "Benzer ücretsiz çözümleri araştır",
        "reason": "Pazardaki seçenekleri ve farklılaşma fırsatlarını anla.",
        "priority": 4,
        "risk": "low",
    },
    {
        "title": "Basit ürün taslağı hazırla",
        "reason": "Fikri küçük ve test edilebilir bir ilk sürüme dönüştür.",
        "priority": 3,
        "risk": "low",
    },
    {
        "title": "İçerik örneklerini insan kontrolüne sun",
        "reason": "Yayın öncesi doğruluk, kalite ve uygunluğu kontrol et.",
        "priority": 2,
        "risk": "low",
    },
]


def build_action_plan():
    """Return tasks ordered by priority, with a human approval boundary."""
    safe_tasks = [task for task in TASKS if task["risk"] == "low"]
    ordered = sorted(safe_tasks, key=lambda task: task["priority"], reverse=True)
    return {
        "goal": "Ücretsiz ve güvenli bir dijital ürün fikrini doğrulamak",
        "steps": ordered,
        "requires_human_approval": [
            "Hesap oluşturma veya dışarıya mesaj gönderme",
            "İçerik yayınlama",
            "Para harcama, ödeme veya sözleşme",
            "Kişisel veri toplama veya paylaşma",
        ],
    }
