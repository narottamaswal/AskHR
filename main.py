"""22 · main.py — entry point: command-line demo, the full secure pipeline.

Run `python ingest.py` once first, then:  python main.py
"""

from hr_assistant.logging_config import configure_logging
from hr_assistant.pipeline import ask, build_plain_assistant
from hr_assistant.tracing import enable_tracing

def main():
    configure_logging()  # show the INPUT/OUTPUT GUARDRAIL + CACHE lines
    enable_tracing()
    print("Connecting to the HR policy assistant...")
    # (agent, cache) — the guarded, cached stack. ask() runs the full
    # input/output safety pipeline around it. Bootstraps ingestion on the
    # first run if the collection is missing.
    agent = build_plain_assistant()
    print("Assistant ready!\n")

    demo_questions = [
        # "What is the dress code for weekdays and meetings?",
        # "Will i get cab service during probation?",
        # "How many paid annual leave days do I get?",
        "If i have 12 annual leaves at the end of this year (till 31st december) how many leaves I will have in next coming year ?"
        # "What is the notice period during probation?",
        # "Can I work from home every day?",
        # "What happens to my leave during my notice period?",
        # "How many weeks of maternity leave am I entitled to?",
    ]

    for question in demo_questions:
        print("=" * 60)
        print("QUESTION:", question)
        print("-" * 60)
        answer = ask(agent, question)
        print("ANSWER:", answer)
        print("=" * 60)
        print()


if __name__ == "__main__":
    main()
