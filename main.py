
import threading
import json
import re
from kivy.config import Config
Config.set("kivy", "window_icon", "app_icon.png")

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
Window.size = (360, 640)
Window.set_icon("app_icon.png")
from kivy.metrics import dp
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.togglebutton import ToggleButton

from ai_engine import ask_ai
def clear_history(self):
    delete_chat_history()
    self.output.text = "Chat history cleared successfully!"
from database import create_database, save_chat, get_chat_history, delete_chat_history


Window.clearcolor = (0.94, 0.96, 1, 1)


class StudyAssistant(App):
    icon = "app_icon.png"

    def build(self):
        create_database()

        self.questions = []
        self.selections = {}
        self.quiz_submitted = False

        self.main_layout = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(10)
        )

        with self.main_layout.canvas.before:
            Color(0.94, 0.96, 1, 1)
            self.bg = RoundedRectangle(
                pos=self.main_layout.pos,
                size=self.main_layout.size,
                radius=[dp(15)]
            )

        self.main_layout.bind(
            pos=self.update_bg,
            size=self.update_bg
        )

        header = BoxLayout(
            orientation="vertical",
            size_hint_y=None,
            height=dp(90),
            spacing=dp(4)
        )

        title = Label(
            text="[b]AI SMART STUDY[/b]",
            markup=True,
            font_size="25sp",
            color=(0.12, 0.20, 0.43, 1)
        )

        subtitle = Label(
            text="Your personal AI learning companion",
            font_size="13sp",
            color=(0.35, 0.40, 0.55, 1)
        )

        header.add_widget(title)
        header.add_widget(subtitle)

        self.main_layout.add_widget(header)
        self.dark_mode = False

        self.theme_button = Button(
            text="🌙 Dark Mode",
            size_hint_y=None,
            height=dp(40),
            background_normal="",
            background_color=(0.25, 0.30, 0.65, 1)
        )

        self.theme_button.bind(on_release=self.toggle_theme)

        self.main_layout.add_widget(self.theme_button)
        settings_btn = Button(
            text="⚙ Settings",
            size_hint_y=None,
            height=dp(42),
            background_normal="",
            background_color=(0.25, 0.30, 0.65, 1)
        )

        settings_btn.bind(on_release=self.show_settings)
        print("Settings button clicked!")
        self.main_layout.add_widget(settings_btn)

        self.topic_input = TextInput(
            hint_text="Enter a question, topic or paragraph...",
            multiline=True,
            size_hint_y=None,
            height=dp(85),
            padding=dp(12),
            background_color=(1, 1, 1, 1),
            foreground_color=(0.12, 0.16, 0.28, 1),
            hint_text_color=(0.50, 0.54, 0.63, 1),
            cursor_color=(0.25, 0.30, 0.85, 1)
        )

        self.main_layout.add_widget(self.topic_input)

        
        self.scroll = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False
        )

        self.page_content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(6),
            size_hint_y=None
        )

        self.page_content.bind(
            minimum_height=self.page_content.setter("height")
        )

        feature_title = Label(
            text="[b]Study Tools[/b]",
            markup=True,
            font_size="18sp",
            color=(0.12, 0.20, 0.43, 1),
            size_hint_y=None,
            height=dp(30),
            halign="left"
        )

        feature_title.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        self.page_content.add_widget(feature_title)

        features = GridLayout(
            cols=2,
            spacing=dp(8),
            size_hint_y=None
        )

        features.bind(
            minimum_height=features.setter("height")
        )

        self.add_feature(features, "Ask AI", self.ask_question, (0.24, 0.34, 0.85, 1))
        self.add_feature(features, "Study Notes", self.generate_notes, (0.43, 0.28, 0.78, 1))
        self.add_feature(features, "Interactive Quiz", self.generate_quiz, (0.12, 0.55, 0.65, 1))
        self.add_feature(features, "Text Summarizer", self.summarize_text, (0.16, 0.48, 0.76, 1))
        self.add_feature(features, "Study Planner", self.study_planner, (0.36, 0.43, 0.75, 1))
        self.add_feature(features, "Chat History", self.show_history, (0.38, 0.36, 0.65, 1))

        self.page_content.add_widget(features)

        clear_history_btn = Button(
            text="Clear Chat History",
            size_hint_y=None,
            height=dp(42),
            background_normal="",
            background_color=(0.85, 0.20, 0.20, 1)
        )

        clear_history_btn.bind(
            on_release=self.clear_history
        )

        self.page_content.add_widget(clear_history_btn)

        output_title = Label(
            text="[b]Your Results[/b]",
            markup=True,
            font_size="17sp",
            color=(0.12, 0.20, 0.43, 1),
            size_hint_y=None,
            height=dp(30),
            halign="left"
        )

        output_title.bind(
            size=lambda obj, value:
            setattr(obj, "text_size", value)
        )

        self.page_content.add_widget(output_title)

        self.content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None,
            padding=dp(12)
        )

        self.content.bind(
            minimum_height=self.content.setter("height")
        )

        self.page_content.add_widget(self.content)

        self.scroll.add_widget(self.page_content)
        self.main_layout.add_widget(self.scroll)

        self.show_message("Welcome! Select a study tool to get started.")

        return self.main_layout


    def update_bg(self, instance, value):
        self.bg.pos = instance.pos
        self.bg.size = instance.size

    def add_feature(self, layout, text, function, color):
        button = Button(
            text=text,
            size_hint_y=None,
            height=dp(65),
            background_normal="",
            background_color=color,
            color=(1, 1, 1, 1),
            font_size="14sp",
            bold=True
        )
        button.bind(on_press=function)
        layout.add_widget(button)

    def clear_content(self):
        self.content.clear_widgets()

    def add_label(self, message, font_size=16):
        label = Label(
            text=message,
            size_hint_y=None,
            halign="left",
            valign="top",
            font_size=f"{font_size}sp",
            color=(0.12, 0.16, 0.28, 1)
        )

        label.bind(
            width=lambda obj, value:
            setattr(obj, "text_size", (value, None))
        )
        label.bind(
            texture_size=lambda obj, value:
            setattr(obj, "height", value[1] + dp(25))
        )

        self.content.add_widget(label)

    def show_howmessage(self, message):
        self.clear_content()
        self.add_label(message)

    def ask_question(self, instance):
        question = self.topic_input.text.strip()

        if not question:
            self.show_message("Please enter a question.")
            return

        self.start_ai(question, "text", question)

    def generate_notes(self, instance):
        topic = self.topic_input.text.strip()

        if not topic:
            self.show_message("Please enter a topic.")
            return

        prompt = (
            f"Generate study notes about {topic}. "
            "Use simple English, headings, definitions, "
            "important points and examples."
        )

        self.start_ai(prompt, "text", f"Study Notes: {topic}")

    def summarize_text(self, instance):
        paragraph = self.topic_input.text.strip()

        if not paragraph:
            self.show_message("Please paste some text first.")
            return

        prompt = f"""
Summarize the following text for a student.
Use simple English and short sentences.
Keep the main ideas and remove unnecessary details.
Use headings and bullet points.
Do not change the original meaning.

Text:
{paragraph}
"""

        self.start_ai(prompt, "text", "Text Summarization")

    def study_planner(self, instance):
        details = self.topic_input.text.strip()

        if not details:
            self.show_message("Enter your subjects and study hours.")
            return

        prompt = f"""
Create a practical 7-day weekly study timetable.

Student information:
{details}

Instructions:
- Include Monday to Sunday.
- Divide time fairly between subjects.
- Include breaks, revision and practice.
- Do not exceed available daily study hours.
- Use simple English.
- Add helpful study tips.
"""

        self.start_ai(prompt, "text", "Weekly Study Planner")

    def generate_quiz(self, instance):
        topic = self.topic_input.text.strip()

        if not topic:
            self.show_message("Please enter a topic.")
            return

        prompt = f"""
Create exactly 10 MCQs about {topic}.

Return ONLY valid JSON. No Markdown or code fences.

Use this structure:
{{
"questions": [
    {{
    "question": "Question text",
    "options": {{
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
    }},
    "answer": "A",
    "explanation": "Short explanation"
    }}
]
}}

Rules:
- Exactly 10 questions.
- Four options per question.
- Answer must be A, B, C or D.
- Use simple English.
"""

        self.start_ai(prompt, "quiz", f"Quiz: {topic}")

    def start_ai(self, prompt, mode, history_question):
        self.show_message("AI is thinking... Please wait.")

        threading.Thread(
            target=self.run_ai,
            args=(prompt, mode, history_question),
            daemon=True
        ).start()

    def run_ai(self, prompt, mode, history_question):
        result = ask_ai(prompt)
        print("AI RESULT:", result)

        if mode == "quiz":
            try:
                clean = result.strip()
                clean = re.sub(r"^```(?:json)?\s*", "", clean)
                clean = re.sub(r"\s*```$", "", clean)

                data = json.loads(clean)
                questions = data["questions"]

                if len(questions) != 10:
                    raise ValueError("Expected 10 questions")

                Clock.schedule_once(
                    lambda dt: self.display_quiz(questions)
                )

            except Exception:
                Clock.schedule_once(
                    lambda dt: self.show_message(
                        "Quiz format error. Please try again."
                    )
                )

        else:
            if not result.startswith("Error:"):
                try:
                    save_chat(history_question, result)
                except Exception as error:
                    print("History saving error:", error)

        Clock.schedule_once(
            lambda dt: self.show_message(result)
            )
    def toggle_theme(self, instance):
        self.dark_mode = not self.dark_mode

        if self.dark_mode:
            Window.clearcolor = (0.08, 0.09, 0.14, 1)
            self.main_layout.canvas.before.clear()

            with self.main_layout.canvas.before:
                Color(0.08, 0.09, 0.14, 1)
                self.bg = RoundedRectangle(
                    pos=self.main_layout.pos,
                    size=self.main_layout.size,
                    radius=[dp(15)]
                )

            self.theme_button.text = "Light Mode"
            self.theme_button.background_color = (0.35, 0.35, 0.45, 1)

        else:
            Window.clearcolor = (0.94, 0.96, 1, 1)
            self.main_layout.canvas.before.clear()

            with self.main_layout.canvas.before:
                Color(0.94, 0.96, 1, 1)
                self.bg = RoundedRectangle(
                    pos=self.main_layout.pos,
                    size=self.main_layout.size,
                    radius=[dp(15)]
                )

            self.theme_button.text = "Dark Mode"
            self.theme_button.background_color = (0.25, 0.30, 0.65, 1)

        self.update_bg(self.main_layout, self.main_layout.size) 
    def show_settings(self, instance):
        self.content.clear_widgets()

        settings_label = Label(
            text="Settings",
            font_size="24sp",
            bold=True,
            color=(0.12, 0.16, 0.28, 1),
            size_hint_y=None,
            height=dp(60)
        )

        self.content.add_widget(settings_label)

        back_btn = Button(
            text="Back to Home",
            size_hint_y=None,
            height=dp(45)
        )

        back_btn.bind(on_release=self.go_home)
        self.content.add_widget(back_btn)    
    def go_home(self, instance):
        self.content.clear_widgets()
        self.show_message("Welcome to AI Smart Study Assistant!")   
   
    def show_message(self, message):
        self.content.clear_widgets()

        message_label = Label(
            text=str(message),
            font_size="15sp",
            font_name="fonts/Poppins-Regular.ttf",
            color=(0.12, 0.16, 0.28, 1),
            size_hint_y=None,
            height=dp(150),
            halign="left",
            valign="top"
        )

        message_label.bind(
            width=lambda obj, value:
            setattr(obj, "text_size", (value, None))
        )

        message_label.bind(
            texture_size=lambda obj, value:
            setattr(obj, "height", value[1] + dp(30))
        )

        self.content.add_widget(message_label)
        Clock.schedule_once(
            lambda dt: self.scroll.scroll_to(
                self.content,
                padding=dp(10),
                animate=True
            ),
            0.2
        )


    def show_history(self, instance):
        self.show_message("Loading chat history...")
        threading.Thread(
            target=self.load_history,
            daemon=True
        ).start()

    def clear_history(self, instance):
        delete_chat_history()
        self.show_message("Chat history cleared successfully!")

    def load_history(self):
        records = get_chat_history()

        Clock.schedule_once(
            lambda dt: self.display_history(records)
        )

    def display_history(self, records):
        self.clear_content()
        self.add_label("Previous Conversations", 20)

        if not records:
            self.add_label("No chat history available yet.")
            return

        for question, answer, created_at in records:
            self.add_label(
                f"Date: {created_at}\n\n"
                f"Your Question:\n{question}\n\n"
                f"AI Answer:\n{answer}"
            )

    def display_quiz(self, questions):
        self.questions = questions
        self.selections = {}
        self.quiz_submitted = False

        self.clear_content()
        self.add_label("Your 10 MCQs Quiz", 21)

        for index, question in enumerate(questions):
            self.add_label(
                f"{index + 1}. {question['question']}"
            )

            for letter in ["A", "B", "C", "D"]:
                option_button = ToggleButton(
                    text=f"{letter}. {question['options'][letter]}",
                    group=f"question_{index}",
                    size_hint_y=None,
                    height=dp(48),
                    halign="left",
                    background_normal="",
                    background_color=(0.85, 0.88, 0.96, 1),
                    color=(0.12, 0.16, 0.28, 1)
                )

                option_button.bind(
                    state=lambda btn, state, i=index, key=letter:
                    self.select_answer(i, key, state)
                )

                self.content.add_widget(option_button)

        submit_button = Button(
            text="Submit Quiz",
            size_hint_y=None,
            height=dp(55),
            background_normal="",
            background_color=(0.24, 0.34, 0.85, 1)
        )
        submit_button.bind(on_press=self.submit_quiz)
        self.content.add_widget(submit_button)

    def select_answer(self, index, letter, state):
        if state == "down" and not self.quiz_submitted:
            self.selections[index] = letter

    def submit_quiz(self, instance):
        if self.quiz_submitted:
            return

        self.quiz_submitted = True

        score = sum(
            1 for index, question in enumerate(self.questions)
            if self.selections.get(index) == question["answer"]
        )

        self.clear_content()
        self.add_label(f"Your Final Score: {score}/10", 25)

        for index, question in enumerate(self.questions):
            correct = question["answer"]
            selected = self.selections.get(index, "Not answered")
            status = "Correct" if selected == correct else "Wrong"

            self.add_label(
                f"{index + 1}. {status}\n"
                f"Your answer: {selected}\n"
                f"Correct answer: {correct}\n"
                f"Explanation: {question['explanation']}"
            )

        retry_button = Button(
            text="Generate New Quiz",
            size_hint_y=None,
            height=dp(50),
            background_normal="",
            background_color=(0.24, 0.34, 0.85, 1)
        )
        retry_button.bind(on_press=self.generate_quiz)
        self.content.add_widget(retry_button)


if __name__ == "__main__":
    StudyAssistant().run()

