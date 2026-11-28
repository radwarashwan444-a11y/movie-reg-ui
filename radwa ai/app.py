"""Agenda Debate Arena: Government (Gemini) vs Opposition (Groq/Llama), one agenda item per round."""
import tempfile

import gradio as gr
from dotenv import load_dotenv

from debaters import PROVIDERS, Debater
from prompts import DEFAULT_AGENDA, MAX_ROUNDS, STYLES, system_prompt

load_dotenv()


def save_transcript(country, style, rows):
    md = [f"# Debate: {country} ({style})\n"]
    for r, topic, who, model, text in rows:
        md.append(f"## Round {r}: {topic}\n**{who}** ({model})\n\n{text}\n")
    f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
    f.write("\n".join(md))
    f.close()
    return f.name


def run(country, style, rounds, custom_agenda, gov_model, opp_model, gemini_key, groq_key):
    country = (country or "").strip()
    if not country:
        raise gr.Error("Please enter a country.")
    rounds = max(1, min(int(rounds), MAX_ROUNDS))  # enforce the 10-round limit

    agenda = [a.strip() for a in (custom_agenda or "").split(";") if a.strip()] or DEFAULT_AGENDA
    agenda = (agenda + DEFAULT_AGENDA)[:MAX_ROUNDS]

    gov = Debater("gov", "gemini", gov_model, gemini_key)
    opp = Debater("opp", "groq", opp_model, groq_key)

    transcript, chat, rows = [], [], []
    for r in range(1, rounds + 1):
        topic = agenda[r - 1]
        chat.append({"role": "assistant", "content": f"📌 **Round {r}/{rounds} · {topic}**"})
        for side, d, label, role in (
            ("gov", gov, "🏛️ Government", "assistant"),
            ("opp", opp, "🗳️ Opposition", "user"),
        ):
            yield chat, f"⏳ Round {r}: {label} is preparing...", None
            try:
                text = d.speak(
                    system_prompt(side, country, topic, style),
                    transcript,
                    f"Agenda item: {topic}. Give your statement on {country}.",
                )
            except Exception as e:
                raise gr.Error(f"{label} ({d.model}) failed: {e}")
            transcript.append((side, text))
            rows.append((r, topic, label, d.model, text))
            chat.append({"role": role, "content": f"**{label}** · `{d.model}`\n\n{text}"})
            yield chat, f"Round {r}: {label} spoke.", None

    yield chat, f"✅ Finished {rounds} round(s).", save_transcript(country, style, rows)


with gr.Blocks(title="Agenda Debate Arena", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        "# ⚖️ Agenda Debate Arena\n"
        f"Government (Google Gemini) vs Opposition (Groq Llama). One agenda topic per round, max {MAX_ROUNDS} rounds.\n\n"
        "⚠️ *Always verify the statistics the models quote.*"
    )
    with gr.Row():
        country = gr.Textbox(label="Country", value="Egypt", scale=2)
        style = gr.Radio(list(STYLES), value="Formal parliament", label="Debate style", scale=3)
    rounds = gr.Slider(1, MAX_ROUNDS, value=3, step=1, label=f"Rounds (max {MAX_ROUNDS})")
    custom_agenda = gr.Textbox(
        label="Custom agenda (optional, separate topics with ;)",
        placeholder="Housing; Tourism; Youth unemployment",
    )
    with gr.Accordion("Models & API keys", open=False):
        with gr.Row():
            gov_model = gr.Dropdown(PROVIDERS["gemini"]["models"], value="gemini-2.5-flash",
                                    label="Government model (Gemini)")
            opp_model = gr.Dropdown(PROVIDERS["groq"]["models"], value="llama-3.3-70b-versatile",
                                    label="Opposition model (Groq)")
        with gr.Row():
            gemini_key = gr.Textbox(label="Gemini API key (optional if in .env)", type="password")
            groq_key = gr.Textbox(label="Groq API key (optional if in .env)", type="password")
    go = gr.Button("▶ Start debate", variant="primary")
    status = gr.Markdown()
    chatbot = gr.Chatbot(type="messages", height=560, label="Debate")
    download = gr.File(label="Download transcript (.md)")

    go.click(run,
             [country, style, rounds, custom_agenda, gov_model, opp_model, gemini_key, groq_key],
             [chatbot, status, download])

if __name__ == "__main__":
    demo.launch()
