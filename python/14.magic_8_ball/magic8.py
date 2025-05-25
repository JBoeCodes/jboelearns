#program that can respond to any Yes or No questions with a different answer each time it executes.
import random
def magic_8_ball():
    responses = [
        "Yes, definitely.",
        "It is certain.",
        "Without a doubt.",
        "You may rely on it.",
        "As I see it, yes.",
        "Most likely.",
        "Outlook good.",
        "Yes.",
        "Signs point to yes.",
        "Reply hazy, try again.",
        "Ask again later.",
        "Better not tell you now.",
        "Cannot predict now.",
        "Concentrate and ask again.",
        "Don't count on it.",
        "My reply is no.",
        "My sources say no.",
        "Outlook not so good.",
        "Very doubtful."
    ]
    
    question = input("Ask a Yes or No question: ")
    print(random.choice(responses))