import requests
from typing import List, Dict, Any
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage


class ApiChatMessageHistory(BaseChatMessageHistory):
    """
    Manages chat history by communicating with a remote History API service.
    """

    def __init__(
        self,
        api_base_url: str,
        user_id: str,
        access_token : str,
        session_id: str,
    ):
        self.get_url = f"{api_base_url}/api/question/module_answer"
        self.post_url = f"{api_base_url}/api/question/save_user_question"
        self.session = requests.Session()


    # Set Authorization header for all requests
        self.session.headers.update({
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"  # Optional but good practice
        })

        self.user_id = user_id
        self.session_id = session_id

    @property
    def messages(self) -> List[BaseMessage]:
        """Retrieve messages by making a GET request to the History API."""
        try:
            response = self.session.post(
                self.get_url, json={"session_id": self.session_id}
            )
            response.raise_for_status()

            data = response.json()
            if not data or "chat_entries" not in data:
                return []

            langchain_messages = []
            for entry in data["chat_entries"]:
                if entry.get("question"):
                    langchain_messages.append(HumanMessage(content=entry["question"]))
                if entry.get("answer") is not None:
                    kwargs = {
                        "source": entry.get("source"),
                        "image": entry.get("image"),
                    }
                    langchain_messages.append(
                        AIMessage(content=entry["answer"], additional_kwargs=kwargs)
                    )
            return langchain_messages

        except requests.exceptions.RequestException as e:
            print(f"Error fetching history from API: {e}")
            return []

    def add_messages(self, messages: List[BaseMessage]) -> None:
        """Save a complete list of messages by posting question-answer pairs."""
        entries = self._messages_to_entries(messages)
        for entry in entries:
            payload = {
                "session_id": self.session_id,
                "question": entry.get("question"),
                "answer": entry.get("answer"),
                "source" : entry.get("source",{}),
                "image" : entry.get("image")
                
            }
            try:
                print('payload' , payload)
                response = self.session.post(self.post_url, json=payload)
                response.raise_for_status()
            except requests.exceptions.RequestException as e:
                print(f"Error saving history via API: {e}")
               
    def _messages_to_entries(self, messages: List[BaseMessage]) -> List[Dict[str, Any]]:
        entries = []
        last_question = None

        for msg in messages:
            if msg.type == "human":
                # Overwrite any previous unanswered question (do not save if no AI response)
                last_question = msg.content

            elif msg.type == "ai":
                if last_question:
                    entries.append({
                        "question": last_question,
                        "answer": msg.content,
                        "source": msg.additional_kwargs.get("source"),
                        "image": msg.additional_kwargs.get("image")
                    })
                    last_question = None
                else:
                    # Orphan AI message without a user prompt
                    print("⚠️ Orphan AIMessage found with no preceding HumanMessage. Skipping.")
                    continue

        # Do NOT append any leftover unanswered question

        return entries
    
    
    def get_human_messages_only(self) -> List[HumanMessage]:
        """Retrieve only HumanMessage entries from the chat history."""
        all_messages = self.messages  # This calls the .messages property
        return [msg for msg in all_messages if isinstance(msg, HumanMessage)]




    def clear(self) -> None:
        """Clear session history via DELETE request."""
        try:
            response = self.session.delete(
                self.get_url, params={"user_id": self.user_id, "session_id": self.session_id}
            )
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            print(f"Error clearing history via API: {e}")
            

    def add_message(self, message: BaseMessage) -> None:
        """Append a single message to history."""
        new_messages = self.messages + [message]
        self.add_messages(new_messages)

    def get_recent_chat_turns(self, max_turns: int = 4) -> List[BaseMessage]:
        """
        Returns the most recent N Human-AI turns, flattened and reversed
        (newest first) for optimal model context processing.
        """
        turns = []
        last_human = None

        for msg in self.messages:
            if isinstance(msg, HumanMessage):
                last_human = msg
            elif isinstance(msg, AIMessage) and last_human:
                turns.append((last_human, msg))
                last_human = None

        # Get only the latest N turns
        recent = turns[-max_turns:]
        
        # Flatten and reverse
        chat_history = []
        for human, ai in reversed(recent):
            chat_history.append(human)
            chat_history.append(ai)

        return chat_history

