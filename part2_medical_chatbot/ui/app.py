"""Streamlit chat screen. It keeps the profile and history, and sends them with every turn."""

import pandas
import streamlit as st
from pydantic import ValidationError

from part2_medical_chatbot.chat.schemas import (
    MAX_HISTORY_MESSAGES,
    MAX_MESSAGE_CHARACTERS,
    ChatMessage,
    ChatRequest,
)
from part2_medical_chatbot.profile.schemas import MemberProfile
from part2_medical_chatbot.ui.chat_api import ChatServiceError, post_turn

WELCOME = (
    "שלום! אני עונה על שאלות על השירותים של קופת החולים שלך. כדי להתחיל, מה שמך?\n\n"
    "Hello! I answer questions about your health fund's services. To start, what is your name?"
)
PAGE_CSS = """<style>
[data-testid="stChatMessage"] :is(p, li) { unicode-bidi: plaintext; text-align: start; }
</style>"""
PHASE_LABELS = {"collection": "Collecting your details", "qa": "Answering your questions"}
MISSING_VALUE = "-"
MISSING_ROW_STYLE = "color: #8a8f98"
COLUMN_WIDTHS = {"Field": 150, "Value": None}
CHAT_HEIGHT_PX = 520
FRESH_CONVERSATION = {
    "profile": MemberProfile(),
    "user_confirmed": False,
    "history": [],
    "phase": "collection",
    "error": None,
    "unverified": [],
}


def main() -> None:
    st.set_page_config(page_title="Health Fund Services Chatbot", layout="wide")
    st.markdown(PAGE_CSS, unsafe_allow_html=True)
    st.title("Israeli health funds: medical services chatbot")
    for key, value in FRESH_CONVERSATION.items():
        st.session_state.setdefault(key, value)
    chat_column, details_column = st.columns([2, 1])
    with details_column:
        _show_details_panel()
    with chat_column:
        messages_box = st.container(height=CHAT_HEIGHT_PX)
        text = st.chat_input("Write in Hebrew or English", max_chars=MAX_MESSAGE_CHARACTERS)
    with messages_box:
        _show_conversation()
        if text:
            _send(text)
            st.rerun()


def _show_details_panel() -> None:
    st.subheader(PHASE_LABELS[st.session_state.phase])
    st.dataframe(
        _details_table().style.apply(_row_style, axis=1),
        hide_index=True,
        use_container_width=True,
        column_config={
            column: st.column_config.TextColumn(width=width, alignment="center")
            for column, width in COLUMN_WIDTHS.items()
        },
    )
    if st.button("New conversation"):
        st.session_state.update(FRESH_CONVERSATION)
        st.rerun()


def _details_table() -> pandas.DataFrame:
    return pandas.DataFrame(
        [
            {"Field": field.replace("_", " "), "Value": _shown(value)}
            for field, value in st.session_state.profile.model_dump().items()
        ]
    )


def _shown(value: object) -> str:
    return MISSING_VALUE if value is None else str(value)


def _row_style(row: pandas.Series) -> list[str]:
    style = MISSING_ROW_STYLE if row["Value"] == MISSING_VALUE else ""
    return [style] * len(row)


def _show_conversation() -> None:
    st.chat_message("assistant").write(WELCOME)
    for message in st.session_state.history:
        st.chat_message(message.role).write(message.content)
    if st.session_state.unverified:
        st.warning("Check with your HMO, part of this answer could not be matched to the sources.")
    if st.session_state.error:
        st.error(st.session_state.error)


def _send(text: str) -> str:
    """Sends the turn. On failure the user's message is dropped so it can be sent again."""
    history = [*st.session_state.history, ChatMessage(role="user", content=text)]
    st.chat_message("user").write(text)
    with st.spinner("Thinking..."):
        try:
            reply = post_turn(
                ChatRequest(
                    profile=st.session_state.profile,
                    user_confirmed=st.session_state.user_confirmed,
                    history=history[-MAX_HISTORY_MESSAGES:],
                )
            )
        except (ChatServiceError, ValidationError) as error:
            st.session_state.error = str(error)
            return "failed"
    st.session_state.update(
        history=[*history, ChatMessage(role="assistant", content=reply.reply)],
        profile=reply.profile,
        user_confirmed=reply.user_confirmed,
        phase=reply.phase,
        error=None,
        unverified=reply.unverified,
    )
    return reply.phase


main()
