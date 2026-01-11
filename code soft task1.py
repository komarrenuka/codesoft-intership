def chatbot():
    print("Chatbot: Hello! I am a rule-based chatbot.")
    print("Chatbot: Type 'exit' to end the conversation.\n")

    while True:
        user_input = input("You: ").lower()

        if user_input == "exit":
            print("Chatbot: Goodbye! Have a great day 😊")
            break

        elif "hello" in user_input or "hi" in user_input:
            print("Chatbot: Hello there! How can I help you?")

        elif "how are you" in user_input:
            print("Chatbot: I'm just a program, but I'm doing great!")

        elif "your name" in user_input:
            print("Chatbot: I am a simple rule-based chatbot.")

        elif "help" in user_input:
            print("Chatbot: I can answer simple questions like greetings or my name.")

        elif "thank you" in user_input or "thanks" in user_input:
            print("Chatbot: You're welcome! 😊")

        else:
            print("Chatbot: Sorry, I don't understand that yet.")

# Run the chatbot
chatbot()
