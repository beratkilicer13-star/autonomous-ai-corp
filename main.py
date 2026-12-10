from agents.ceo import run_company_review
from agents.ai_engine import generate_ai_summary
from agents.planner import build_action_plan
from agents.operations import build_operations_dashboard


def main():
    print("\n=== AUTONOMOUS AI CORP ===")
    print("Ücretsiz başlangıç prototipi")
    print("Dış işlemler ve para hareketleri otomatik yapılmaz.\n")

    report = run_company_review()
    print(report)

    print("\n=== AI MODEL ANALİZİ ===")
    print(generate_ai_summary(report))

    print("\n=== GÖREV PANOSU ===")
    dashboard = build_operations_dashboard(build_action_plan())
    for task in dashboard:
        print(f"{task['id']} [{task['status'].upper()}] {task['title']}")
    print("\nGörev durumu bu cihazda data/company_state.json dosyasında saklanır.")


if __name__ == "__main__":
    main()
