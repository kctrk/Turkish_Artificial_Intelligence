import chainlit as cl
import PyPDF2
import docx
import base64
import datahorse as dh
import pandas as pd
from io import BytesIO
from PIL import Image
from langchain.chains import ConversationalRetrievalChain
from langchain_community.chat_models import ChatOllama
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from src.create_chain_retrievers import create_chain_retriever
from src.process_text_to_speech import speak_async
 
 
async def process_pdf(file: cl.File) -> ConversationalRetrievalChain:
    await cl.Message(content=f"📄✨ Processing the PDF file: **`{file.name}`**... Please hold on! ⏳").send()
    pdf = PyPDF2.PdfReader(file.path)
    pdf_text = ""
    for page in pdf.pages:
        pdf_text += page.extract_text()
    return await create_chain_retriever(texts=pdf_text, source_prefix="pdf")
 
 
async def process_txt(file: cl.File) -> ConversationalRetrievalChain:
    await cl.Message(content=f"📜✨🐍 Processing the text/python file: **`{file.name}`**... Please wait a moment! ⏳").send()
    with open(file.path, "r", encoding="utf-8") as txt_file:
        txt_text = txt_file.read()
    return await create_chain_retriever(texts=txt_text, source_prefix="txt")
 
 
async def process_word(file: cl.File) -> ConversationalRetrievalChain:
    await cl.Message(content=f"📄📝 Processing the Word document: **`{file.name}`**... Please wait! ⏳").send()
    doc = docx.Document(file.path)
    doc_text = "\n".join([para.text for para in doc.paragraphs])
    return await create_chain_retriever(texts=doc_text, source_prefix="docx")
 
 
async def process_python(file: cl.File) -> ConversationalRetrievalChain:
    return await process_txt(file=file)
 
 
def prompt_func(data: dict) -> list:
    text = data["text"]
    image = data["image"]
    image_part = {
        "type": "image_url",
        "image_url": f"data:image/jpeg;base64,{image}",
    }
    content_parts = []
    text_part = {"type": "text", "text": text}
    content_parts.append(image_part)
    content_parts.append(text_part)
    human_message = [HumanMessage(content=content_parts)]
    return human_message
 
 
async def process_img(file: cl.File, user_message: str) -> str:
    await cl.Message(content=f"🖼️ Processing your image file '{file.name}'... Please hold on while I work on it!").send()
    pil_image = Image.open(file.path)
    buffered = BytesIO()
    pil_image.save(buffered, format="JPEG")
    image_str_b64 = base64.b64encode(buffered.getvalue()).decode("utf-8")
    llm = ChatOllama(model="llava-llama3")
    chain = RunnableLambda(prompt_func) | llm | StrOutputParser()
    answer_chain = await chain.ainvoke({"text": user_message, "image": image_str_b64})
    await cl.Message(content=answer_chain).send()
    return answer_chain
 
 
async def process_csv(file: cl.File) -> pd.DataFrame:
    await cl.Message(content=f"📊 Processing your CSV file '{file.name}'... Please wait while I analyze the data!").send()
    df_horse = dh.read(file.path)
    return df_horse
 
 
async def handle_attachment(user_message: cl.Message) -> None:
    pdf_files = [file for file in user_message.elements if file.mime == "application/pdf"]
    txt_files = [file for file in user_message.elements if file.mime == "text/plain"]
    docx_files = [file for file in user_message.elements if file.mime == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    py_files = [file for file in user_message.elements if file.name.endswith(".py")]
    image_files = [file for file in user_message.elements if file.mime.startswith("image/")]
    csv_files = [file for file in user_message.elements if file.mime == "text/csv"]
 
    if pdf_files:
        file = pdf_files[0]
        chain = await process_pdf(file=file)
        cl.user_session.set("chain", chain)
 
    elif txt_files:
        file = txt_files[0]
        chain = await process_txt(file=file)
        cl.user_session.set("chain", chain)
 
    elif docx_files:
        file = docx_files[0]
        chain = await process_word(file=file)
        cl.user_session.set("chain", chain)
 
    elif py_files:
        file = py_files[0]
        chain = await process_python(file=file)
        cl.user_session.set("chain", chain)
 
    elif image_files:
        file = image_files[0]
        chain = await process_img(file=file, user_message=user_message)
        cl.user_session.set("chain", chain)
 
    elif csv_files:
        file = csv_files[0]
        chain = await process_csv(file=file)
        cl.user_session.set("chain", chain)
 
        user_message = user_message.content.strip()
        answer = chain.chat(user_message)
 
        await cl.Message(content=answer).send()
 
 
async def handle_files_from_audio_message(elements: list, user_message: str) -> None:
    file_types = {
        "pdf": [file for file in elements if file.mime == "application/pdf"],
        "txt": [file for file in elements if file.mime == "text/plain"],
        "docx": [file for file in elements if file.mime == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"],
        "py": [file for file in elements if file.name.endswith(".py")],
        "image": [file for file in elements if file.mime.startswith("image/")],
        "csv": [file for file in elements if file.mime == "text/csv"]
    }
 
    for file_type, files in file_types.items():
        if files:
            file = files[0]
            try:
                if file_type == "pdf":
                    chain = await process_pdf(file=file)
                    cl.user_session.set("chain", chain)
 
                elif file_type == "txt":
                    chain = await process_txt(file=file)
                    cl.user_session.set("chain", chain)
 
                elif file_type == "docx":
                    chain = await process_word(file=file)
                    cl.user_session.set("chain", chain)
 
                elif file_type == "py":
                    chain = await process_python(file=file)
                    cl.user_session.set("chain", chain)
 
                elif file_type == "image":
                    chain = await process_img(file=file, user_message=user_message)
                    cl.user_session.set("chain", chain)
                    await speak_async(answer=chain)
 
                elif file_type == "csv":
                    chain = await process_csv(file=file)
                    cl.user_session.set("chain", chain)
                    answer = chain.chat(user_message)
 
                    await cl.Message(content=answer).send()
 
            except Exception as e:
                print(f"Error during the {file.name} processing: {e}")
                continue