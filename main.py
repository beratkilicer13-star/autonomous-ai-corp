from agents.ceo import run_company_review

def main():
    print("\n=== AUTONOMOUS AI CORP ===")
    print("Ücretsiz başlangıç prototipi")
    print("Bu sürüm gerçek para harcamaz ve dış sistemlerde işlem yapmaz.\n")

    report = run_company_review()
    print(report)

if __name__ == "__main__":
    main()
