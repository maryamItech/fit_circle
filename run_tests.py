
import json
import csv
from pathlib import Path

from src.main import process_message
from src.availability import generate_availability

TEST_MESSAGES = [
    "بدي ملعب بادل بكرا الساعة 7 المسا بالمزة، نحنا 4",
    "هل يوجد ملعب كرة قدم خالٍ مساء الجمعة بالقرب من مالكي لعشرة أشخاص؟",
    "في ملعب فاضي اليوم؟",
    "I want to book a padel court tomorrow at 6 pm in Mezzeh for 4 players",
    "بدي ملعب كرة سلة اليوم الساعة 5 بالمزة",
    "بدي ملعب كرة قدم بكرا الساعة 8 بالمزة لعشرة لاعبين",
    "بدي ملعب بادل",
    "Can I book football بكرا الساعة 7 المسا?",
    "بدي ملعب تنس يوم الأحد الساعة 4 لمدة ساعتين",
    "بدي ملعب كرة قدم مبارح الساعة 5",
    "بدي ملعب بادل بكرا الساعة 7 المسا بالمزة لمدة ساعة ونحنا 4",
]

# Generate the fake availability data first
generate_availability()

results = []

for i, message in enumerate(TEST_MESSAGES, start=1):
    print(f"Running test {i}/10...")

    result = process_message(message)

    results.append({
        "test_number": i,
        "customer_message": message,
        "extracted_booking": json.dumps(
            result["booking"],
            ensure_ascii=False
        ),
        "assistant_response": result["response"],
    })

# Save results to CSV
output_path = Path("results")
output_path.mkdir(exist_ok=True)

csv_file = output_path / "test_results.csv"

with open(csv_file, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=[
            "test_number",
            "customer_message",
            "extracted_booking",
            "assistant_response",
        ],
    )
    writer.writeheader()
    writer.writerows(results)

print(f"\nAll tests completed!")
print(f"Results saved to: {csv_file}")
