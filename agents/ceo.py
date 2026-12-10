from agents.research import research_market
from agents.product import suggest_product
from agents.marketing import create_marketing_plan
from agents.finance import create_budget_notes

def run_company_review():
    product = suggest_product()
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
    lines.extend([
        "",
        "ONAY GEREKLİ:",
        "Yayınlama, hesap açma, mesaj gönderme, ödeme ve sözleşme gibi dış işlemler",
        "bu prototipte otomatik yapılmaz; insan onayı gerekir.",
    ])
    return "\n".join(lines)
