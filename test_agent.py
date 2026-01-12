from agent import AutoStreamAgent


def run_test(title, messages):
    print("\n" + "=" * 60)
    print(f"🧪 TEST CASE: {title}")
    print("=" * 60)

    agent = AutoStreamAgent()

    for msg in messages:
        print(f"\nUser: {msg}")
        response = agent.chat(msg)
        print(f"Agent: {response}")


if __name__ == "__main__":

    run_test(
        "Greeting Flow",
        [
            "Hi",
            "Hello there"
        ]
    )

   
    run_test(
        "Pricing Inquiry Flow",
        [
            "Can you tell me about your pricing?",
            "What is included in the Pro plan?"
        ]
    )

  
    run_test(
        "High-Intent Lead Flow",
        [
            "I want to sign up for the Pro plan",
            "My name is Sricharan",
            "sricharan@example.com",
            "YouTube"
        ]
    )

    print("\n✅ ALL TESTS COMPLETED SUCCESSFULLY\n")
