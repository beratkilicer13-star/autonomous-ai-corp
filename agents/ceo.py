from agents.research import research_market
from agents.product import suggest_product
from agents.marketing import create_marketing_plan
from agents.finance import create_budget_notes
from agents.planner import build_action_plan


def run_company_review():
    product = suggest_product()
    plan = build_action_plan()
    lines = [
        "=== CEO RAPORU ===",
        "",
        "1) İlk ürün fikri",
        f"   {product['idea']}",
        f"   İlk sürüm: {product['first_version']}",
        f"   Doğrulama: {product['validation']}",
        "",
        "2) Pazar araştırması görevleri",
    ]
    lines.extend(f"   - {item}" for item in research_market())
    lines.extend(["", "3) Pazarlama planı"])
    lines.extend(f"   - {item}" for item in create_marketing_plan())
    lines.extend(["", "4) Bütçe ve güvenlik"])
    lines.extend(f"   - {item}" for item in create_budget_notes())
    lines.extend(["", "5) CEO'nun önceliklendirdiği sonraki adımlar"])
    lines.append(f"   Hedef: {plan['goal']}")
    for index, task in enumerate(plan["steps"], start=1):
        lines.append(f"   {index}. {task['title']} — {task['reason']}")
    lines.extend(["", "İNSAN ONAYI GEREKEN İŞLEMLER"])
    lines.extend(f"   - {item}" for item in plan["requires_human_approval"])
    lines.extend([
        "",
        "NOT: Bu sürüm kural tabanlı bir planlayıcıdır; henüz büyük dil modeli değildir.",
        "Kendi başına ödeme yapmaz, hesap açmaz, mesaj göndermez veya içerik yayınlamaz.",
    ])
    return "\n".join(lines)
