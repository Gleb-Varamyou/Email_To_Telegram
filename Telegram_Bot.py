from telegram import Update, Message, User, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode
from telegram import Bot
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters, CallbackQueryHandler, CallbackContext
import datetime
import numpy as np
import json
import copy
import schedule
import threading
import time
import asyncio
from unittest.mock import MagicMock
from dotenv import load_dotenv
import os
import imaplib
import email
from datetime import datetime, timedelta
from email import policy
from bs4 import BeautifulSoup
from Email_To_Telegram import Fetch
import pickle
import json

with open("data.pkl", "rb") as file:
    data = pickle.load(file)

with open("Data_Insert.json", "r") as file:
    Insertion = json.load(file)

Mail = imaplib.IMAP4_SSL("imap.gmail.com")

Mail.login(Insertion["Email"], Insertion["Email Code"])

Mail.select("INBOX")

chat_id = None
user_id = None
Email_period = 300 # seconds

#Create API token for access
API_TOKEN = Insertion["API_TOKEN"]
#Create bot
bot = Bot(token=API_TOKEN)

async def check_emails(context):
    
    with open("data.pkl", "rb") as file:
        data = pickle.load(file)
    await bot.send_message(
        chat_id=data["chat_id"],
        text="Search for Email...",
        )
    
    Emails, last_uid = await asyncio.to_thread(Fetch, data["last_uid"])
    data["last_uid"] = last_uid
    with open("data.pkl", "wb") as file:
        pickle.dump(data, file)

    for x in Emails:
        Text=f"""The subject of the email is "{x["Subject"]}". The email was sent by {x["Sender"]} and received by {x["Recipient"]} on {x["Date"]}."""
        await bot.send_message(
        chat_id=data["chat_id"],
        text=Text,
        )
        Body =x["Body_Plain"]
        L_Body = len(Body)
        for i in range(0, L_Body, 4096):
            await bot.send_message(
            chat_id=data["chat_id"],
            text=Body[i:i+4096],
            )
        await bot.send_message(
        chat_id=data["chat_id"],
        text="____________________________________",
        )



# /help provide help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    #get user message
    user = update.message.from_user
    #get user id
    user_id = user.id
    #return Id of the user
    await update.message.reply_text(f'Id: {user_id}')


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    global chat_id, user_id
    chat_id = update.effective_chat.id
    user_id = update.effective_user.id

    data["chat_id"] = chat_id
    data["user_id"] = user_id
    with open("data.pkl", "wb") as file:
       pickle.dump(data, file)

    await update.message.reply_text(
        f"Chat ID: {data["chat_id"]}\nUser ID: {data["user_id"]}"
    )
    
# /forcast Command (Fixed typo)
async def forecast(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text('Here is your forecast!')


# /button Command to Send the Button

def response(text: str) -> str:
    processed: str = text.lower()
    if "hello" in text:
        return "Hey there!"
    return "What"
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message_type: str = update.message.chat.type
    text: str = update.message.text
    respon: str = response(text)
    await update.message.reply_text(respon)
    #await update.message.reply_text("Wealth redistribution through taxation is necessary to create a fair society.", reply_markup=reply_markup)
# Main Function
def main() -> None:
    application = ApplicationBuilder().token(API_TOKEN).build()

    # Command Handlers
    application.add_handler(CommandHandler("start", start))




    application.job_queue.run_repeating(
    check_emails,
    interval=Email_period,
    first=0,
    )

    # Start the Bot
    application.run_polling()

if __name__ == '__main__':
    try:
        main()
    finally:
        Mail.logout()



