import os
import smtplib
import datetime
import gspread
import requests
from dotenv import load_dotenv
from oauth2client.service_account import ServiceAccountCredentials
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


load_dotenv()

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465
FROM_EMAIL = os.getenv("MY_EMAIL")
FROM_PASSWORD = os.getenv("MY_PASSWORD")  
GEMINI_API_KEY = os.getenv("GEMINI_API")




scope = ["https://www.googleapis.com/auth/spreadsheets","https://www.googleapis.com/auth/drive"]
creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
client = gspread.authorize(creds)
sheet = client.open("Birthday").worksheet("Sheet1")  


data = sheet.get_all_values()
today = datetime.date.today()


for row in data[1:]:  
    name = row[0].strip()
    email = row[1].strip()
    birthday_str = row[2].strip()

  

    if not birthday_str:
        continue

    try:
        birth_date = datetime.datetime.strptime(birthday_str, "%Y-%m-%d").date()
    except ValueError:
        print(f"⚠️ Skipping {name}: Invalid date format ({birthday_str})")
        continue

    if birth_date.day == today.day and birth_date.month == today.month:
        
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={GEMINI_API_KEY}"
        payload = {
            "contents": [{
                "parts": [{"text": f"Write a short, warm, and fun birthday message for with proper punctuations {name}."}]
            }]
        }
        headers = {"Content-Type": "application/json"}

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=10)
            response.raise_for_status()
            message = response.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print(f"⚠️ Gemini API failed for {name}, using fallback. Error: {e}")
            message = f"Happy Birthday {name}! 🎉 Wishing you joy and success ahead."

        
        msg = MIMEMultipart("alternative")
        msg["From"] = FROM_EMAIL
        msg["To"] = email
        msg["Subject"] = f" Happy Birthday {name} 🎂!"

        body = f"<p style='font-family: Arial; font-size:15px;'>{message}</p>"
       
        msg.attach(MIMEText(body, "html"))

        
        try:
            with smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT) as server:
                server.login(FROM_EMAIL, FROM_PASSWORD)
                server.sendmail(FROM_EMAIL, email, msg.as_string())
            print(f"✅ Sent birthday email to {name}")
        except Exception as e:
            print(f"❌ Failed to send email to {name}: {e}")
