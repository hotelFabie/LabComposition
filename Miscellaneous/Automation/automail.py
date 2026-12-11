
import smtplib
import openpyxl
from email.message import EmailMessage
from getpass import getpass

#En av mina andra mejladresser! :D
users_file = "fake_users.xlsx"

#Konstanta värden
sender = "...@gmail.com"
password = getpass("Lösenord: ")

smtp_server = "smtp.gmail.com"
smtp_port = 465

#Preppa struktur för mejl
def create_email(name, invoice_number, recipient):
    email = EmailMessage()
    
    email["Subject"] = ""
    email["From"] = sender
    email["To"] = recipient

    email.set_content(f"""
Goddag till {name}, hoppas julstämningen börjar kicka in!

Vi vill bara påminna dig om decemberfakturan, med numret {invoice_number}.
Du kan hantera din faktura genom portalen på våran sida: snabbetal.se

Med vänlig hälsning,
Snabbetal AB
""")

    return email

#_______________________________________________________________

#https://www.geeksforgeeks.org/python/reading-excel-file-using-python/
def send_emails():
    workbook = openpyxl.load_workbook(users_file, read_only=True)
    sheet = workbook.active 
    
    smtp = smtplib.SMTP_SSL(
        smtp_server, 
        smtp_port
    )
    
    smtp.login(sender, password)

    try:
        for row in sheet.iter_rows(min_row=2, values_only=True):

            name, invoice_number, recipient = row[:3]

            email = create_email(
                name, invoice_number, recipient
            ) 

            smtp.send_message(email)

            print(f"Mejl skickat till {recipient}!")

    finally:
        if smtp:
            smtp.quit()

        workbook.close()

if __name__ == "__main__":
    send_emails()