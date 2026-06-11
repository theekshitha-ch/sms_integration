import requests
from kivy.app import App
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.properties import StringProperty
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout

Window.clearcolor = (0.95, 0.95, 0.95, 1)

# Ensure this matches your Django server IP
BASE_URL = "http://127.0.0.1:8000/api/" 

SESSION = {"id": None, "user": ""}
TEMP = {"phone": "", "pass": ""}

Builder.load_string("""
<LoginScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 50
        spacing: 20
        Label:
            text: "SECURE SMS LOGIN"
            color: 0,0,0,1
            font_size: '24sp'
        TextInput:
            id: phone
            hint_text: "Phone Number"
            multiline: False
        TextInput:
            id: password
            hint_text: "Password"
            password: True
            multiline: False
        Label:
            id: status
            text: ""
            color: 1, 0, 0, 1
        Button:
            text: "LOGIN"
            background_color: 0.1, 0.5, 0.8, 1
            on_release: root.do_login()
        Button:
            text: "Create New Account"
            background_color: 0,0,0,0
            color: 0.1, 0.5, 0.8, 1
            on_release: root.manager.current = 'signup'

<SignupScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 50
        spacing: 20
        Label:
            text: "REGISTRATION"
            color: 0,0,0,1
        TextInput:
            id: n_phone
            hint_text: "Your Phone"
        TextInput:
            id: n_pass
            hint_text: "Password"
        Label:
            id: s_status
            text: ""
        Button:
            text: "REQUEST OTP"
            background_color: 0.1, 0.7, 0.3, 1
            on_release: root.req_otp()
        Button:
            text: "Back"
            on_release: root.manager.current = 'login'

<VerifyScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 50
        spacing: 20
        Label:
            text: "VERIFY OTP"
            color: 0,0,0,1
        TextInput:
            id: otp
            hint_text: "6-Digit Code"
            font_size: '32sp'
        Label:
            id: v_status
            text: ""
        Button:
            text: "VERIFY & REGISTER"
            on_release: root.verify()

<MainScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 30
        spacing: 15
        Label:
            text: "User: " + root.username
            color: 0.1, 0.5, 0.8, 1
            size_hint_y: None
            height: 40
        TextInput:
            id: target
            hint_text: "Recipient (+...)"
            multiline: False
            size_hint_y: None
            height: 50
        TextInput:
            id: msg
            hint_text: "Message Content"
        Label:
            id: m_status
            text: ""
            bold: True
        Button:
            text: "SEND SMS"
            background_color: 0.1, 0.7, 0.3, 1
            on_release: root.send()
        BoxLayout:
            size_hint_y: None
            height: 50
            spacing: 10
            Button:
                text: "HISTORY"
                on_release: root.manager.current = 'history'
            Button:
                text: "LOGOUT"
                on_release: root.manager.current = 'login'

<HistoryScreen>:
    BoxLayout:
        orientation: 'vertical'
        padding: 10
        Label:
            text: "Vertical History Logs"
            color: 0,0,0,1
            size_hint_y: None
            height: 50
            bold: True
        ScrollView:
            GridLayout:
                id: history_list
                cols: 1
                size_hint_y: None
                height: self.minimum_height
                spacing: 10
                padding: 10
        Button:
            text: "BACK"
            size_hint_y: None
            height: 50
            on_release: root.manager.current = 'main'
""")

class LoginScreen(Screen):
    def do_login(self):
        try:
            res = requests.post(BASE_URL+"login/", json={"username": self.ids.phone.text, "password": self.ids.password.text})
            if res.status_code == 200:
                SESSION["id"], SESSION["user"] = res.json()["user_id"], res.json()["username"]
                self.manager.get_screen('main').username = SESSION["user"]
                self.manager.current = 'main'
            else: self.ids.status.text = "Login Failed"
        except: self.ids.status.text = "Server Offline"

class SignupScreen(Screen):
    def req_otp(self):
        TEMP["phone"], TEMP["pass"] = self.ids.n_phone.text, self.ids.n_pass.text
        res = requests.post(BASE_URL+"signup/otp/", json={"username": TEMP["phone"]})
        if res.status_code == 200: self.manager.current = 'verify'
        else: self.ids.s_status.text = res.json().get('error', 'Error')

class VerifyScreen(Screen):
    def verify(self):
        data = {"username": TEMP["phone"], "password": TEMP["pass"], "otp": self.ids.otp.text}
        res = requests.post(BASE_URL+"signup/verify/", json=data)
        if res.status_code == 201: self.manager.current = 'login'
        else: self.ids.v_status.text = "Invalid Code"

class MainScreen(Screen):
    username = StringProperty("")
    def on_enter(self):
        self.ids.target.text, self.ids.msg.text, self.ids.m_status.text = "", "", ""
        
    def send(self):
        if not self.ids.target.text or not self.ids.msg.text:
            self.ids.m_status.text = "Error: Fields cannot be empty"
            self.ids.m_status.color = (1, 0, 0, 1)
            return

        res = requests.post(BASE_URL+"send/", json={
            "user_id": SESSION["id"], 
            "phone": self.ids.target.text, 
            "message": self.ids.msg.text
        })
        
        if res.status_code == 200:
            # Show the "SMS Sent" confirmation
            self.ids.m_status.text = "SMS Sent Successfully!"
            self.ids.m_status.color = (0, 0.6, 0, 1) # Green
            
            # Clear inputs for next time
            self.ids.target.text = ""
            self.ids.msg.text = ""
        else:
            self.ids.m_status.text = "Error: Server failed to send"
            self.ids.m_status.color = (1, 0, 0, 1)

class HistoryScreen(Screen):
    def on_enter(self):
        # Clear the old list widgets before loading new ones
        self.ids.history_list.clear_widgets()
        
        res = requests.get(BASE_URL+f"history/?user_id={SESSION['id']}")
        if res.status_code == 200:
            history_data = res.json()
            if not history_data:
                self.ids.history_list.add_widget(Label(text="No messages found", color=(0.5,0.5,0.5,1)))
            
            for m in history_data:
                # Create a vertical block for each message
                row = BoxLayout(orientation='vertical', size_hint_y=None, height=80, padding=5)
                
                # Header: Time and Recipient
                header = Label(
                    text=f"[{m['time']}] To: {m['recipient']}", 
                    color=(0.1, 0.5, 0.8, 1), 
                    bold=True, 
                    halign='left', 
                    text_size=(Window.width - 40, None)
                )
                
                # Body: The Message
                body = Label(
                    text=m['body'], 
                    color=(0.2, 0.2, 0.2, 1), 
                    halign='left', 
                    text_size=(Window.width - 40, None)
                )
                
                row.add_widget(header)
                row.add_widget(body)
                self.ids.history_list.add_widget(row)

class SmsApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(SignupScreen(name='signup'))
        sm.add_widget(VerifyScreen(name='verify'))
        sm.add_widget(MainScreen(name='main'))
        sm.add_widget(HistoryScreen(name='history'))
        return sm

if __name__ == "__main__":
    SmsApp().run()