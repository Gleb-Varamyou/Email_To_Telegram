from dotenv import load_dotenv
import os
import imaplib
import email
from datetime import datetime, timedelta, timezone
from email import policy
from bs4 import BeautifulSoup
import html2text
import pickle
import json




with open("Data_Insert.json", "r") as file:
    Insertion = json.load(file)

Mail = imaplib.IMAP4_SSL("imap.gmail.com")

Mail.login(Insertion["Email"], Insertion["Email Code"])

Mail.select("INBOX")
def Fetch(Last_Uid):
    Mail.noop()
    Mail.select("INBOX")  # Refresh mailbox
    Emails = []

    status, data = Mail.uid("SEARCH", None, f"UID {Last_Uid}:*")


    uids = data[0].split()

    print(f"Number of Emails: {len(uids)}")
    print(f"Last UID: {Last_Uid}")
    Data_To_Read = ""
    last_uid = Last_Uid
    if len(uids) == 1:
        return [], last_uid
    uids=uids[1:]  # Exclude the last UID
    for uid in uids:
        
        Status, Data = Mail.uid("FETCH", uid, "(RFC822)")
        raw_email = Data[0][1]
        MSG = email.message_from_bytes(raw_email, policy=policy.default)

        Subject = MSG["Subject"]
        
        Body = ""
        Sender = MSG["From"]
        Recipient = MSG["To"]
        Date = MSG["Date"]
        Message_id = MSG["Message-ID"]
        print(Message_id)
        plain_part = MSG.get_body(preferencelist=("plain",))

        html_part = MSG.get_body(preferencelist=("html"))

        if html_part is not None:
            Body_HTML = html_part.get_content()
        else:
            Body_HTML = ""

        soup = BeautifulSoup(Body_HTML, "html.parser")


        text = html2text.html2text(Body_HTML)

        if plain_part is not None:
            Body_Plain = plain_part.get_content()
        else:
            Body_Plain = text
        Body_HTML = text

        

        Emails.append({"Subject" : Subject, "Sender" : Sender, "Recipient": Recipient, "Date": Date, "ID" : Message_id, "Body_Plain": Body_Plain, "Body_HTML":Body_HTML})

        print("-" * 50)
        last_uid = int(uid)
        
    return Emails, last_uid


'''
Text = BeautifulSoup(Data_To_Read, "html.parser").get_text()



def Split_Text(Text, Chunk_Size=200, Overlap=50):
    Chunks = []
    
    for i in range(0, len(Text), Chunk_Size - Overlap):
        Chunks.append(Text[i:i+Chunk_Size])

    return Chunks

Chunks = Split_Text(Text)
'''