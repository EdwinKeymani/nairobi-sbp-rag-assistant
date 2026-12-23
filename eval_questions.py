from app import index_folder, answer_question

QUESTIONS = [
    "Where do I start my Single Business Permit application in Nairobi?",
    "What documents do I need to bring or upload?",
    "What are the 4 steps to obtain a Single Business Permit in the physical procedure?",
    "How long does the application process take according to the procedure guide?",
    "What is the application fee separate from the main permit fee?",
    "What information goes into the BR-1 registration form?",
    "Which areas of the BR-1 form should an applicant leave blank?",
    "What broad business categories are listed on the Nairobi permit schedule?",
    # Unanswerable questions (should trigger the refusal gate)
    "Can I pay my Nairobi Single Business Permit in monthly installments via M-Pesa Fuliza?",
    "What is the exact 2026 waiver procedure for a newly registered youth startup in Westlands?",
]

if __name__ == "__main__":
    index_folder()
    print("\n" + "=" * 60)
    print("RUNNING 10 APPLICANT EVALUATION QUESTIONS")
    print("=" * 60)
    for idx, q in enumerate(QUESTIONS, start=1):
        print(f"\nQ{idx}: {q}")
        print(answer_question(q))
        print("-" * 60)
