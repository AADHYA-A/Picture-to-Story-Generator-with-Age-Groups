import gradio as gr
import model
from config import app_config


AGE_GROUPS = list(model.AGE_TONE_PROFILES.keys())


def clear():
    return None, 50, 0.7, None, None, AGE_GROUPS[2]  # default Adults


# FIX 6: dummy fn so Gradio 3 accepts the .change() with _js
def _noop():
    return None


def create_interface():
    js_enable_darkmode = """() => {
        document.querySelector('body').classList.add('dark');
    }"""
    js_toggle_darkmode = """() => {
        if (document.querySelectorAll('.dark').length) {
            document.querySelector('body').classList.remove('dark');
        } else {
            document.querySelector('body').classList.add('dark');
        }
    }"""

    with gr.Blocks(
        title=app_config.title, theme=app_config.theme, css=app_config.css
    ) as app:
        # FIX 5: Gradio 3 uses js= not _js= on app.load
        app.load(fn=None, inputs=None, outputs=None, js=js_enable_darkmode)

        with gr.Row():
            darkmode_checkbox = gr.Checkbox(
                label="Dark Mode", value=True, interactive=True
            )
            # FIX 6 + FIX 4: provide dummy fn, remove api_name=False
            darkmode_checkbox.change(
                fn=_noop, inputs=None, outputs=None, _js=js_toggle_darkmode
            )

        with gr.Row():
            with gr.Column():
                gr.Markdown(
                    """
                    # 📖 The Storyteller
                    **Craft captivating narratives from images — tailored to every age!**  
                    <br>
                    Upload an image, pick your **Age Group**, **Story Genre**, **Writing Style**,
                    **Story Length**, and **Creativity Index** — then hit **Generate Story**.  
                    You'll get both a **text story** and an **audio narration** 🎧  
                    <br>
                    *Models may take a few seconds to load on first run.*
                    """
                )

        with gr.Row():
            with gr.Column():
                image = gr.Image(type="filepath", label="Upload an Image")

                gr.Markdown("### 👤 Who's the story for?")
                age_group = gr.Radio(
                    choices=AGE_GROUPS,
                    value=AGE_GROUPS[2],
                    label="Age Group",
                    elem_classes="age-radio",
                )

                with gr.Row():
                    with gr.Column():
                        genre = gr.Dropdown(
                            label="Story Genre:",
                            value="Poetry",
                            choices=app_config.genre,
                        )
                        style = gr.Dropdown(
                            label="Story Writing Style:",
                            value="Cinematic",
                            choices=app_config.writing_style_list,
                        )
                    with gr.Column():
                        word_count = gr.Slider(
                            label="Story Length (words):",
                            minimum=30,
                            maximum=200,
                            value=50,
                            step=10,
                        )
                        creativity = gr.Slider(
                            label="Creativity Index:",
                            minimum=0.3,
                            maximum=1.0,
                            value=0.7,
                            step=0.1,
                        )

                with gr.Row():
                    submit_button = gr.Button(
                        value="✨ Generate Story", elem_classes="orange-button"
                    )
                    # FIX 1: gr.ClearButton does not exist in Gradio 3 — use plain Button
                    clear_button = gr.Button(
                        value="🗑️ Clear", elem_classes="gray-button"
                    )

            with gr.Column():
                story = gr.Textbox(
                    label="📝 Story:",
                    placeholder="Your generated story will appear here...",
                    lines=16,
                )
                gr.Markdown("### 🎧 Listen to the Story")
                # FIX 3: autoplay= is not a valid param in Gradio 3 — removed
                audio_out = gr.Audio(
                    label="Audio Narration",
                    type="filepath",
                    elem_classes="audio-player",
                )

        with gr.Row():
            with gr.Accordion("Expand for examples:", open=False):
                gr.Examples(
                    examples=[
                        ["assets/examples/nature-wolf.jpg",         "Poetry",               "Symbolic",       80,  0.8, "🧒 Kids (4–10)"],
                        ["assets/examples/emotions-portrait.jpg",   "Fiction",              "Cinematic",     100,  0.7, "🎒 Teenagers (11–17)"],
                        ["assets/examples/fantasy-forest.jpg",      "Surrealism",           "Non-linear",    120,  1.0, "🧑 Adults (18–59)"],
                        ["assets/examples/city-night.jpg",          "Horror",               "Narrative",      90,  0.6, "👴 Seniors (60+)"],
                        ["assets/examples/adventure-mountain.jpg",  "Children Literature",  "Experimental",   70,  0.9, "🧒 Kids (4–10)"],
                    ],
                    fn=model.generate_story,
                    inputs=[image, genre, style, word_count, creativity, age_group],
                    outputs=[story, audio_out],
                    run_on_click=True,
                )

        submit_button.click(
            fn=model.generate_story,
            inputs=[image, genre, style, word_count, creativity, age_group],
            outputs=[story, audio_out],
        )
        # Clear button resets all outputs (replaces gr.ClearButton + image.clear())
        clear_button.click(
            fn=clear,
            inputs=[],
            outputs=[image, word_count, creativity, story, audio_out, age_group],
        )

    return app


if __name__ == "__main__":
    app = create_interface()
    app.launch()
