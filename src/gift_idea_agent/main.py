from dotenv import load_dotenv

load_dotenv()

from gift_idea_agent.crew import GiftIdeaCrew


def get_user_input() -> dict:
    print("\n🎁 Gift Recommendation Agent for Kids")
    print("=" * 40)

    age = input("\nChild's age (in years): ").strip()
    gender = input("Child's gender (boy/girl): ").strip()
    budget = input("Budget in INR (e.g. 1000): ").strip()
    interests = input("Interests (e.g. dinosaurs, art, STEM, sports): ").strip()

    return {
        "age": age,
        "gender": gender,
        "budget": budget,
        "interests": interests,
    }


def run():
    inputs = get_user_input()

    print(f"\n🔍 Searching gifts for a {inputs['age']} year old {inputs['gender']}")
    print(f"   Interests: {inputs['interests']}")
    print(f"   Budget: ₹{inputs['budget']}")
    print("\n⏳ Searching Amazon, Flipkart, and FirstCry...\n")

    crew = GiftIdeaCrew()
    result = crew.crew().kickoff(inputs=inputs)

    print("\n" + "=" * 60)
    print(result)


if __name__ == "__main__":
    run()
