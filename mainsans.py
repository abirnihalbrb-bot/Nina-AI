# =========================================================
# NINA AI ULTRA FINAL
# Voice Assistant + Notifications + Memory + Floating Style
# Arabic + Chinese + Korean + English
# =========================================================

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.animation import Animation
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle

import requests
import json
import re
import os
import random
import datetime
import threading

# =========================================================
# FONT
# =========================================================

LabelBase.register(
    name="Noto",
    fn_regular="NotoSansCJK.ttf",
    fn_bold="NotoSansCJK.ttf"
)

# =========================================================
# WINDOW
# =========================================================

Window.clearcolor = (1, 0.93, 0.97, 1)

# =========================================================
# MEMORY
# =========================================================

MEMORY_FILE = "memory.json"

default_memory = {
    "name": "",
    "likes": [],
    "notes": [],
    "history": [],
    "mood": "happy"
}

if os.path.exists(MEMORY_FILE):

    try:

        with open(
            MEMORY_FILE,
            "r",
            encoding="utf-8"
        ) as f:

            memory = json.load(f)

    except:

        memory = default_memory

else:

    memory = default_memory

# =========================================================
# VOICE + TTS
# =========================================================

VOICE = False

try:

    from jnius import autoclass
    from time import sleep

    PythonActivity = autoclass(
        'org.kivy.android.PythonActivity'
    )

    Locale = autoclass(
        'java.util.Locale'
    )

    TextToSpeech = autoclass(
        'android.speech.tts.TextToSpeech'
    )

    activity = PythonActivity.mActivity

    tts = TextToSpeech(activity, None)

    sleep(1)

    tts.setPitch(1.15)

    tts.setSpeechRate(0.90)

    VOICE = True

except Exception as e:

    print(e)

# =========================================================
# NOTIFICATION
# =========================================================

def send_notification(title, text):

    try:

        from plyer import notification

        notification.notify(
            title=title,
            message=text,
            timeout=8
        )

    except Exception as e:

        print(e)

# =========================================================
# LOGIN SCREEN
# =========================================================

class LoginScreen(Screen):

    def __init__(self, **kwargs):

        super().__init__(**kwargs)

        layout = BoxLayout(
            orientation='vertical',
            spacing=20,
            padding=40
        )

        title = Label(
            text="♡ Nina AI ♡",
            font_name="Noto",
            font_size="30sp",
            color=(1, 0.4, 0.7, 1)
        )

        avatar = Image(
            source="icon.gif",
            anim_delay=0.08,
            allow_stretch=True
        )

        self.name_input = TextInput(
            hint_text="Your Name...",
            multiline=False,
            font_name="Noto",
            font_size="20sp",
            background_normal='',
            background_active='',
            background_color=(1, 1, 1, 1),
            foreground_color=(0.2, 0.1, 0.2, 1)
        )

        btn = Button(
            text="♡ Enter ♡",
            font_name="Noto",
            background_normal='',
            background_color=(1, 0.55, 0.82, 1),
            color=(1, 1, 1, 1),
            size_hint=(1, 0.25)
        )

        btn.bind(
            on_press=self.login
        )

        layout.add_widget(title)
        layout.add_widget(avatar)
        layout.add_widget(self.name_input)
        layout.add_widget(btn)

        self.add_widget(layout)

    def login(self, instance):

        name = self.name_input.text.strip()

        if not name:
            return

        memory["name"] = name

        with open(
            MEMORY_FILE,
            "w",
            encoding="utf-8"
        ) as f:

            json.dump(
                memory,
                f,
                ensure_ascii=False,
                indent=2
            )

        self.manager.current = "chat"

# =========================================================
# CHAT UI
# =========================================================

class ChatUI(BoxLayout):

    def __init__(self, **kwargs):

        super().__init__(
            orientation='vertical',
            **kwargs
        )

        self.padding = 15
        self.spacing = 12

        # =====================================================
        # BACKGROUND
        # =====================================================

        with self.canvas.before:

            Color(1, 0.93, 0.97, 1)

            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[30]
            )

        self.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        # =====================================================
        # TOP BAR
        # =====================================================

        top = BoxLayout(
            size_hint=(1, 0.08)
        )

        title = Label(
            text=f"♡ Nina | {memory['name']}",
            font_name="Noto",
            font_size="22sp",
            color=(1, 0.3, 0.6, 1)
        )

        top.add_widget(title)

        self.add_widget(top)

        # =====================================================
        # AVATAR
        # =====================================================

        self.avatar_container = AnchorLayout(
            size_hint=(1, 0.32)
        )

        self.avatar = Image(
            source="icon.gif",
            anim_delay=0.07,
            size_hint=(None, None),
            size=(260, 260),
            allow_stretch=True
        )

        self.avatar_container.add_widget(
            self.avatar
        )

        self.add_widget(
            self.avatar_container
        )

        # =====================================================
        # CHAT
        # =====================================================

        self.scroll = ScrollView(
            size_hint=(1, 0.42)
        )

        self.chat = Label(
            text=f"♡ Welcome back {memory['name']} ✨",
            markup=True,
            size_hint_y=None,
            font_name="Noto",
            font_size="20sp",
            color=(0.2, 0.1, 0.2, 1),
            padding=(25, 25),
            halign="center",
            valign="top"
        )

        self.chat.bind(
            texture_size=self.update_height
        )

        self.scroll.add_widget(
            self.chat
        )

        self.add_widget(
            self.scroll
        )

        # =====================================================
        # INPUT
        # =====================================================

        bottom = BoxLayout(
            size_hint=(1, 0.14),
            spacing=10,
            padding=5
        )

        self.input = TextInput(
            hint_text="Say: هاي نينا...",
            multiline=False,
            font_name="Noto",
            font_size="18sp",
            background_normal='',
            background_active='',
            background_color=(1, 1, 1, 1),
            foreground_color=(0.2, 0.1, 0.2, 1),
            cursor_color=(1, 0.4, 0.8, 1)
        )

        # =====================================================
        # MIC BUTTON
        # =====================================================

        self.mic_btn = Button(
            text="🎤",
            font_name="Noto",
            size_hint=(0.18, 1),
            background_normal='',
            background_color=(1, 0.7, 0.85, 1),
            color=(1, 1, 1, 1)
        )

        self.mic_btn.bind(
            on_press=self.fake_voice
        )

        # =====================================================
        # SEND BUTTON
        # =====================================================

        self.btn = Button(
            text="♡ Send",
            font_name="Noto",
            size_hint=(0.28, 1),
            background_normal='',
            background_color=(1, 0.55, 0.82, 1),
            color=(1, 1, 1, 1)
        )

        self.btn.bind(
            on_press=self.send_message
        )

        bottom.add_widget(self.input)
        bottom.add_widget(self.mic_btn)
        bottom.add_widget(self.btn)

        self.add_widget(bottom)

        # =====================================================
        # RANDOM NOTIFICATIONS
        # =====================================================

        Clock.schedule_interval(
            self.random_notification,
            900
        )

    # =====================================================
    # BACKGROUND UPDATE
    # =====================================================

    def update_bg(self, *args):

        self.bg.pos = self.pos

        self.bg.size = self.size

    # =====================================================
    # HEIGHT
    # =====================================================

    def update_height(self, instance, value):

        self.chat.height = max(
            value[1],
            self.scroll.height
        )

        self.chat.text_size = (
            self.width - 50,
            None
        )

    # =====================================================
    # NOTIFICATIONS
    # =====================================================

    def random_notification(self, dt):

        msgs = [

            "اشتقتلك ♡",

            "لا تنسي ترتاحي ✨",

            "الصينية ماشية مليح؟ ☾",

            "نينا هنا إذا احتجتيني ♥",

            "كيفاش راكي اليوم؟ ♡"

        ]

        send_notification(
            "Nina ♡",
            random.choice(msgs)
        )

    # =====================================================
    # AVATAR ANIMATION
    # =====================================================

    def start_animation(self):

        Animation.stop_all(self.avatar)

        anim = (

            Animation(
                size=(300, 300),
                duration=0.25
            )

            +

            Animation(
                size=(260, 260),
                duration=0.25
            )

        )

        anim.repeat = True

        anim.start(self.avatar)

    def stop_animation(self):

        Animation.stop_all(self.avatar)

        self.avatar.size = (260, 260)

    # =====================================================
    # MIC BUTTON
    # =====================================================

    def fake_voice(self, instance):

        self.chat.text = (
            "🎤 Voice Mode Ready\n"
            "قولي: هاي نينا ♡"
        )

        send_notification(
            "Nina Voice",
            "Voice Mode Activated 🎤"
        )

    # =====================================================
    # SEND
    # =====================================================

    def send_message(self, instance):

        text = self.input.text.strip()

        if not text:
            return

        self.input.text = ""

        self.chat.text = "✦ Nina is thinking... ♡"

        self.start_animation()

        threading.Thread(
            target=self.ask_nina,
            args=(text,)
        ).start()

    # =====================================================
    # AI
    # =====================================================

    def ask_nina(self, text):

        global memory

        try:

            if "اسمي" in text:

                memory["name"] = text.replace(
                    "اسمي",
                    ""
                ).strip()

            if "نحب" in text:

                memory["likes"].append(text)

            if "تذكري" in text:

                memory["notes"].append(text)

            memory["history"].append(
                f"User: {text}"
            )

            memory["history"] = memory["history"][-20:]

            with open(
                MEMORY_FILE,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    memory,
                    f,
                    ensure_ascii=False,
                    indent=2
                )

        except:
            pass

        # =====================================================
        # LANGUAGE
        # =====================================================

        arabic = re.search(r'[\u0600-\u06FF]', text)

        chinese = re.search(r'[\u4e00-\u9fff]', text)

        korean = re.search(r'[\uac00-\ud7af]', text)

        if arabic:

            prompt = f"""
ردي بدارجة جزائرية لطيفة.

اسم المستخدم:
{memory['name']}

الأشياء التي يحبها:
{memory['likes']}

الملاحظات:
{memory['notes']}

آخر المحادثات:
{memory['history']}

رسالة المستخدم:
{text}
"""

            try:
                tts.setLanguage(Locale("ar"))
            except:
                pass

        elif chinese:

            prompt = f"""
请用中文自然回复。

用户:
{memory['name']}

消息:
{text}
"""

            try:
                tts.setLanguage(Locale("zh"))
            except:
                pass

        elif korean:

            prompt = f"""
한국어로 자연스럽게 대답해줘.

사용자:
{memory['name']}

메시지:
{text}
"""

            try:
                tts.setLanguage(Locale("ko"))
            except:
                pass

        else:

            prompt = f"""
Reply naturally in English.

User:
{memory['name']}

Message:
{text}
"""

            try:
                tts.setLanguage(Locale("en"))
            except:
                pass

        # =====================================================
        # API
        # =====================================================

        url = (
            "https://text.pollinations.ai/openai?safe=false&model=openai"
        )

        reply = ""

        try:

            response = requests.post(

                url,

                json={
                    "messages": [
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                },

                timeout=25
            )

            if response.status_code == 200:

                reply = response.json()[
                    "choices"
                ][0]["message"]["content"]

            else:

                reply = "⚠ API Error"

        except Exception as e:

            reply = str(e)

        Clock.schedule_once(
            lambda dt: self.finish_reply(reply),
            0
        )

    # =====================================================
    # FINISH
    # =====================================================

    def finish_reply(self, reply):

        self.chat.text = reply

        send_notification(
            "Nina ♡",
            reply[:70]
        )

        if VOICE:

            try:

                tts.speak(
                    str(reply),
                    0,
                    None
                )

            except:
                pass

        Clock.schedule_once(
            lambda dt: self.stop_animation(),
            2
        )

# =========================================================
# APP
# =========================================================

class NinaApp(App):

    icon = "icon.png"

    def build(self):

        sm = ScreenManager()

        login = LoginScreen(
            name="login"
        )

        chat_screen = Screen(
            name="chat"
        )

        chat_screen.add_widget(
            ChatUI()
        )

        sm.add_widget(login)
        sm.add_widget(chat_screen)

        if memory["name"]:

            sm.current = "chat"

        else:

            sm.current = "login"

        return sm

# =========================================================
# RUN
# =========================================================

if __name__ == "__main__":

    NinaApp().run()