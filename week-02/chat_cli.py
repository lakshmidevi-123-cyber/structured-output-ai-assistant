"""Interactive command line client for the Week 02 chat backend."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chat_backend import ChatError, ChatSession, select_provider


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default="mock", help="mock, openai, or gemini")
    args = parser.parse_args()
    try:
        provider = select_provider(args.provider)
    except ChatError as exc:
        print(f"[configuration error] {exc}")
        return
    session = ChatSession(provider)
    print(f"Provider: {provider.name} | Type a message; 'exit' quits.")
    while True:
        try:
            message = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print("\nChat ended.")
            break
        if message.strip().lower() in {"exit", "quit"}:
            print("Chat ended.")
            break
        try:
            result = session.send(message)
            print(f"Assistant [{result.mode}]: {result.text}")
        except ChatError as exc:
            print(f"[chat error] {exc}")


if __name__ == "__main__":
    main()
