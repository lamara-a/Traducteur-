import threading

import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

LANGUES = {
    "Détecter": "auto",
    "Français": "fr",
    "Anglais": "en",
    "Espagnol": "es",
    "Allemand": "de",
    "Italien": "it",
    "Portugais": "pt",
    "Arabe": "ar",
    "Chinois": "zh-CN",
    "Japonais": "ja",
    "Russe": "ru",
}

URL = "https://translate.googleapis.com/translate_a/single"


def traduire(texte, source, cible):
    params = {
        "client": "gtx",
        "sl": source,
        "tl": cible,
        "dt": "t",
        "q": texte,
    }
    r = requests.get(URL, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    return "".join(part[0] for part in data[0] if part[0])


class Traducteur(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=10, **kwargs)

        langues = BoxLayout(size_hint_y=None, height=50, spacing=10)
        self.src = Spinner(text="Détecter", values=list(LANGUES))
        self.dst = Spinner(
            text="Anglais", values=[l for l in LANGUES if l != "Détecter"]
        )
        inverser = Button(text="⇄", size_hint_x=None, width=60)
        inverser.bind(on_release=self.inverser)
        langues.add_widget(self.src)
        langues.add_widget(inverser)
        langues.add_widget(self.dst)
        self.add_widget(langues)

        self.entree = TextInput(hint_text="Texte à traduire", multiline=True)
        self.add_widget(self.entree)

        self.bouton = Button(text="Traduire", size_hint_y=None, height=55)
        self.bouton.bind(on_release=self.lancer)
        self.add_widget(self.bouton)

        self.sortie = Label(text="", halign="left", valign="top")
        self.sortie.bind(
            size=lambda w, s: setattr(w, "text_size", (s[0], None))
        )
        self.add_widget(self.sortie)

    def inverser(self, *_):
        if self.src.text == "Détecter":
            return
        self.src.text, self.dst.text = self.dst.text, self.src.text
        self.entree.text = self.sortie.text

    def lancer(self, *_):
        texte = self.entree.text.strip()
        if not texte:
            return
        self.bouton.disabled = True
        self.sortie.text = "Traduction..."
        threading.Thread(target=self.travail, args=(texte,), daemon=True).start()

    def travail(self, texte):
        try:
            res = traduire(texte, LANGUES[self.src.text], LANGUES[self.dst.text])
        except Exception as e:
            res = f"Erreur : {e}"
        Clock.schedule_once(lambda dt: self.fin(res))

    def fin(self, res):
        self.sortie.text = res
        self.bouton.disabled = False


class TraductionApp(App):
    def build(self):
        self.title = "Traducteur"
        return Traducteur()


if __name__ == "__main__":
    TraductionApp().run()
