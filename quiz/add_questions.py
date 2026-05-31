from quiz.models import Question

# Add your questions here
questions = [
    {
        "text": "What is the capital of France?",
        "options": ["Berlin", "London", "Paris", "Rome"],
        "correct_index": 2,
        "level": 1
    },
    {
        "text": "Which planet is known as the Red Planet?",
        "options": ["Earth", "Mars", "Jupiter", "Saturn"],
        "correct_index": 1,
        "level": 1
    },
    {
        "text": "Who wrote 'To Kill a Mockingbird'?",
        "options": ["Harper Lee", "Mark Twain", "Ernest Hemingway", "F. Scott Fitzgerald"],
        "correct_index": 0,
        "level": 2
    },
    {
        "text": "What is the largest ocean on Earth?",
        "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
        "correct_index": 3,
        "level": 2
    },
    {
        "text": "What is the chemical symbol for Gold?",
        "options": ["Au", "Ag", "Gd", "Go"],
        "correct_index": 0,
        "level": 3
    }
]

def run():
    for q in questions:
        Question.objects.get_or_create(
            text=q["text"],
            defaults={
                "options": q["options"],
                "correct_index": q["correct_index"],
                "level": q["level"]
            }
        )
    print("Questions added!")
