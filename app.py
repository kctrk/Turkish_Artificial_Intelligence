import os
import sys


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

import chainlit as cl
from dotenv import load_dotenv
from chainlit.types import ThreadDict

from src.select_starters import select_starter
from src.select_chat_profiles import select_chat_profile, initialize_chat_profile
from src.process_user_messages import process_user_message
from src.process_user_audios import process_audio_chunk, audio_answer
from src.process_user_files import handle_attachment
from src.resume_chats import resume_chat
from src.db_manager import init_db, save_message
from src.sql_query_tool import create_sql_agent_for_db, is_sql_query

load_dotenv()

@cl.set_chat_profiles
async def chat_profile():
    return await select_chat_profile()

@cl.on_chat_start
async def on_chat_start():
    init_db()
   
   
    sql_agent = create_sql_agent_for_db(model_name="llama3.2")
    cl.user_session.set("sql_agent", sql_agent)

    chat_profile_name = cl.user_session.get("chat_profile")
    await initialize_chat_profile(chat_profile=chat_profile_name)

@cl.set_starters
async def set_starters():
    return await select_starter()

@cl.on_audio_chunk
async def on_audio_chunk(audio_chunk: cl.AudioChunk):
    await process_audio_chunk(audio_chunk=audio_chunk)

@cl.on_audio_end
async def on_audio_end(elements: list):
    chat_profile_name = cl.user_session.get("chat_profile")
    model_name = await initialize_chat_profile(chat_profile=chat_profile_name)
    await audio_answer(elements=elements, model_name=model_name)

@cl.on_message
async def on_message(user_message: cl.Message):
    try:
        session_id = cl.user_session.get("id")
        chat_profile_name = cl.user_session.get("chat_profile")
        model_name = await initialize_chat_profile(chat_profile=chat_profile_name)
        sql_agent = cl.user_session.get("sql_agent")

        save_message(session_id, "user", user_message.content)

        if user_message.elements:
            await handle_attachment(user_message=user_message)

        if is_sql_query(user_message.content) and sql_agent:
            result = sql_agent.invoke({"input": user_message.content})
            response_text = result.get("output", "Sonuç bulunamadı.")
            await cl.Message(content=response_text).send()
            save_message(session_id, "assistant", response_text)
        else:
            await process_user_message(user_message=user_message, model_name=model_name)

    except Exception as e:
        print(f"HATA: {e}")
        await cl.Message(content=f"Bir hata oluştu: {e}").send()

@cl.on_chat_resume
async def on_chat_resume(thread: ThreadDict):
    await resume_chat(thread=thread)