"""Ten end-to-end example messages. Running this file calls the configured LLM API."""
from src.main import process_message
from src.availability import generate_availability

generate_availability()

MESSAGES = [
    "بدي ملعب بادل بكرا الساعة 7 المسا بالمزة، نحنا 4",
    "هل يوجد ملعب كرة قدم خالٍ مساء الجمعة بالقرب من مالكي لعشرة أشخاص؟",
    "في ملعب فاضي اليوم؟",
    "I want to book a padel court tomorrow at 6 PM in Mezzeh for 4 players, 60 minutes.",
    "بدي football بالمزة tomorrow الساعة 18:00 for 10 players لمدة ساعة",
    "Can I book basketball in Abu Rummaneh on Friday at 19:00 for 8 people for 60 minutes?",
    "بدي ملعب بادل اليوم الساعة 20:00 بالمزة، 4 لاعبين، 90 دقيقة",
    "Book football in Malki today at 17:00 for 10 players for 60 minutes.",
    "بدي ملعب تنس بكرا الساعة 7، نحنا 2 لمدة ساعة",
    "بدي ملعب كرة قدم بكرا الساعة 19:00 ببرامكة لعشرة أشخاص لمدة 60 دقيقة"
]

if __name__ == "__main__":
    for i, message in enumerate(MESSAGES, start=1):
        try:
            booking, response = process_message(message)
            print(f"\nTEST {i}\nINPUT: {message}\nJSON: {booking}\nRESPONSE: {response}")
        except Exception as exc:
            print(f"\nTEST {i} ERROR: {exc}")
