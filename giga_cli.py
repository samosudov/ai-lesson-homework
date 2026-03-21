#!/usr/bin/env python3
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import List

from dotenv import load_dotenv
from gigachat import GigaChat, MessagesRole, Messages, Chat

load_dotenv()


DEFAULT_MODEL = "GigaChat-2"
DEFAULT_TEMPERATURE = 1.0


def get_credentials() -> str:
    env_value = os.getenv("GIGACHAT_CREDENTIALS")
    if not env_value:
        raise RuntimeError(
            "Environment variable GIGACHAT_CREDENTIALS is not set. "
            "Please export it before running the script."
        )
    return env_value


@dataclass
class ChatState:
    client: GigaChat
    model_name: str = DEFAULT_MODEL
    temperature: float = DEFAULT_TEMPERATURE
    system_prompt: str = ""
    messages: List[Messages] = field(default_factory=list)

    def reset_history(self) -> None:
        self.messages.clear()
        if self.system_prompt:
            self.messages.append(
                Messages(role=MessagesRole.SYSTEM, content=self.system_prompt)
            )

    def set_system_prompt(self, prompt: str) -> None:
        self.system_prompt = prompt
        self.reset_history()


def create_client(model_name: str) -> GigaChat:
    return GigaChat(credentials=get_credentials(), model=model_name, verify_ssl_certs=False)


def handle_command(line: str, state: ChatState) -> bool:
    raw = line.strip()
    if not raw.startswith("/"):
        return False

    if raw == "/quit":
        raise SystemExit

    if raw == "/reset":
        state.reset_history()
        print("History reset.")
        return True

    if raw.startswith("/model "):
        model_name = raw[len("/model ") :].strip()
        if not model_name:
            print("Usage: /model <name>")
            return True
        state.model_name = model_name
        state.client = create_client(model_name)
        print(f"Model set to: {state.model_name}")
        return True

    if raw.startswith("/temp "):
        temp_value = raw[len("/temp ") :].strip()
        if not temp_value:
            print("Usage: /temp <temperature value>")
            return True
        try:
            temperature = float(temp_value)
        except ValueError:
            print("Temperature must be a number, e.g. 0.7")
            return True
        state.temperature = temperature
        print(f"Temperature set to: {state.temperature}")
        return True

    if raw.startswith("/system "):
        prompt = raw[len("/system ") :].strip()
        if not prompt:
            print("Usage: /system <system prompt>")
            return True
        state.set_system_prompt(prompt)
        print("System prompt updated.")
        return True

    print("Unknown command. Available: /model, /temp, /system, /reset, /quit")
    return True


def chat_once(user_input: str, state: ChatState) -> str:
    if not state.messages and state.system_prompt:
        state.messages.append(
            Messages(role=MessagesRole.SYSTEM, content=state.system_prompt)
        )

    state.messages.append(
        Messages(role=MessagesRole.USER, content=user_input),
    )

    payload = Chat(messages=state.messages, temperature=state.temperature)

    try:
        response = state.client.chat(payload)
    except Exception as e:
        error_msg = f"Ошибка при запросе к GigaChat: {e}"
        print(error_msg)
        return error_msg

    assistant_message = response.choices[0].message.content
    state.messages.append(
        Messages(role=MessagesRole.ASSISTANT, content=assistant_message),
    )

    return assistant_message


def main() -> None:
    client = create_client(DEFAULT_MODEL)
    state = ChatState(client=client)

    print(f"Balances: {state.client.get_balance()}")
    print(f"Models: {state.client.get_models()}")
    print("Type /quit to exit, /reset to clear history.")

    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if not line:
            continue

        try:
            if handle_command(line, state):
                continue
        except SystemExit:
            print("Bye!")
            break

        reply = chat_once(line, state)
        print(reply)


if __name__ == "__main__":
    main()
