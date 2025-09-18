import tkinter as tk
from tkinter import scrolledtext, messagebox
import pandas as pd
import pyttsx3
import threading
import time
import os
from PIL import Image, ImageTk
import openai
from dotenv import load_dotenv

# =====================
# تحميل مفاتيح البيئة
# =====================
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# =====================
# ملفات التخزين
# =====================
accounts_file = "accounts.csv"
data_file = "user_data.csv"
session_file = "session.txt"

try:
    accounts = pd.read_csv(accounts_file)
except:
    accounts = pd.DataFrame(columns=["username","password"])
    accounts.to_csv(accounts_file,index=False)

try:
    user_data = pd.read_csv(data_file)
except:
    user_data = pd.DataFrame(columns=["role","message"])
    user_data.to_csv(data_file,index=False)

# =====================
# الصوت
# =====================
engine = pyttsx3.init()
def speak(text):
    threading.Thread(target=lambda: engine.say(text) or engine.runAndWait(),daemon=True).start()

# =====================
# الذكاء الاصطناعي (Chat Completions الجديد)
# =====================
def ask_ai(question):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "أنت المساعد الذكي 'Oman AI'."},
            {"role": "user", "content": question}
        ],
        max_tokens=150
    )
    return response.choices[0].message["content"].strip()

# =====================
# شاشة تسجيل الدخول
# =====================
def login_screen():
    login_win = tk.Toplevel(root)
    login_win.title("تسجيل الدخول إلى Oman AI")
    login_win.geometry("400x500")
    login_win.configure(bg="white")

    tk.Label(login_win,text="مرحبًا بك في Oman AI",font=("Arial",16,"bold"),bg="white").pack(pady=10)
    tk.Label(login_win,text="اسم المستخدم:",bg="white").pack()
    username_entry = tk.Entry(login_win,width=30)
    username_entry.pack(pady=5)
    tk.Label(login_win,text="كلمة المرور:",bg="white").pack()
    password_entry = tk.Entry(login_win,width=30,show="*")
    password_entry.pack(pady=5)

    def do_login():
        user=username_entry.get().strip()
        pwd=password_entry.get().strip()
        if ((accounts["username"] == user) & (accounts["password"] == pwd)).any():
            with open(session_file,"w",encoding="utf-8") as f:
                f.write(user)  # حفظ المستخدم الحالي
            messagebox.showinfo("نجاح","تم تسجيل الدخول ✅")
            login_win.destroy()
            root.deiconify()  # إظهار الواجهة الرئيسية
        else:
            messagebox.showerror("خطأ","بيانات الدخول غير صحيحة ❌")

    def do_register():
        user=username_entry.get().strip()
        pwd=password_entry.get().strip()
        if user=="" or pwd=="":
            messagebox.showwarning("تنبيه","أدخل جميع البيانات")
            return
        if user in accounts["username"].values:
            messagebox.showwarning("تنبيه","هذا المستخدم موجود بالفعل")
            return
        accounts.loc[len(accounts)]={"username":user,"password":pwd}
        accounts.to_csv(accounts_file,index=False)
        messagebox.showinfo("نجاح","تم إنشاء الحساب ✅")

    def ai_register():
        suggestion=ask_ai("اقترح لي اسم مستخدم وكلمة مرور قوية لتسجيل حساب")
        messagebox.showinfo("اقتراح AI",suggestion)

    tk.Button(login_win,text="تسجيل الدخول",command=do_login,bg="#007A3D",fg="white").pack(pady=5)
    tk.Button(login_win,text="إنشاء حساب",command=do_register,bg="#D71A28",fg="white").pack(pady=5)
    tk.Button(login_win,text="تسجيل عبر Oman AI 🤖",command=ai_register,bg="#555555",fg="white").pack(pady=5)

# =====================
# واجهة الشات
# =====================
root = tk.Tk()
root.title("Oman AI")
root.geometry("700x550")
root.withdraw()  # إخفاء الواجهة الرئيسية حتى تسجيل الدخول

# الخلفية العمانية
try:
    bg_image = Image.open("oman_dagger_bg.png")
    bg_image = bg_image.resize((700,550),Image.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)
    bg_label = tk.Label(root,image=bg_photo)
    bg_label.place(x=0,y=0,relwidth=1,relheight=1)
except:
    root.configure(bg="#F0F0F0")

chat_area = scrolledtext.ScrolledText(root,wrap=tk.WORD,state='disabled',font=("Arial",12),bg="white")
chat_area.pack(padx=10,pady=10,fill=tk.BOTH,expand=True)
chat_area.tag_config("user",foreground="#D71A28")
chat_area.tag_config("ai",foreground="#007A3D")
chat_area.tag_config("tip",foreground="#FFB400")

user_entry = tk.Entry(root,width=70,font=("Arial",12))
user_entry.pack(padx=10,pady=5,side=tk.LEFT,fill=tk.X,expand=True)

def send_message():
    user_input=user_entry.get().strip()
    if not user_input: return
    chat_area.configure(state='normal')
    chat_area.insert(tk.END,f"أنت: {user_input}\n","user")
    chat_area.configure(state='disabled')
    user_entry.delete(0,tk.END)
    user_data.loc[len(user_data)]={"role":"user","message":user_input}
    user_data.to_csv(data_file,index=False)
    ai_response=ask_ai(user_input)
    chat_area.configure(state='normal')
    chat_area.insert(tk.END,f"Oman AI: {ai_response}\n\n","ai")
    chat_area.configure(state='disabled')
    chat_area.see(tk.END)
    user_data.loc[len(user_data)]={"role":"AI","message":ai_response}
    user_data.to_csv(data_file,index=False)
    speak(ai_response)

def give_tip():
    tip = ask_ai("أعطني نصيحة عشوائية")
    chat_area.configure(state='normal')
    chat_area.insert(tk.END,f"💡 نصيحة: {tip}\n\n","tip")
    chat_area.configure(state='disabled')
    chat_area.see(tk.END)
    speak(tip)

def logout():
    if os.path.exists(session_file):
        os.remove(session_file)  # حذف الجلسة
    root.withdraw()
    login_screen()

send_button = tk.Button(root,text="إرسال",command=send_message,bg="#007A3D",fg="white")
send_button.pack(padx=10,pady=5,side=tk.RIGHT)

tk.Button(root,text="نصيحة",command=give_tip,bg="#D71A28",fg="white").pack(padx=5,pady=5,side=tk.LEFT)
tk.Button(root,text="🔒 تسجيل الخروج",command=logout,bg="gray",fg="white").pack(padx=5,pady=5,side=tk.LEFT)

# =====================
# بدء البرنامج مع التحقق من الجلسة
# =====================
if os.path.exists(session_file):
    with open(session_file,"r",encoding="utf-8") as f:
        current_user=f.read().strip()
    if current_user:  # إذا كان فيه مستخدم محفوظ
        root.deiconify()
    else:
        login_screen()
else:
    login_screen()

root.mainloop()
