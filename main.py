from agents.ceo import run_company_review
from agents.ai_engine import generate_ai_summary


def main():
    print("\n=== AUTONOMOUS AI CORP ===")
    print("Ücretsiz başlangıç prototipi")
    print("Bu sürüm kendi başına para harcamaz veya dışarıda işlem yapmaz.\n")

    report = run_company_review()
    print(report)

    print("\n=== AI MODEL ANALİZİ ===")
    print(generate_ai_summary(report))


if __name__ == "__main__":
    main()
