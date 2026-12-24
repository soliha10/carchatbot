import gradio as gr

FONT = [gr.themes.GoogleFont("Inter"), "system-ui", "-apple-system", "Segoe UI", "Roboto", "Noto Sans",
        "sans-serif"]
FONT_MONO = [gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "SFMono-Regular", "Menlo", "monospace"]

THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.indigo,
    secondary_hue=gr.themes.colors.slate,
    neutral_hue=gr.themes.colors.slate,
    radius_size=gr.themes.sizes.radius_lg,
    text_size=gr.themes.sizes.text_md,
    spacing_size=gr.themes.sizes.spacing_md,
    font=FONT,
    font_mono=FONT_MONO,
).set(
    body_background_fill="#f5f7fb",
    body_background_fill_dark="#0b1020",
    body_text_color="#0f172a",
    body_text_color_dark="#e2e8f0",
    body_text_color_subdued="#64748b",
    body_text_color_subdued_dark="#94a3b8",
    block_background_fill="#ffffff",
    block_background_fill_dark="#111827",
    block_border_color="#e6e9f0",
    block_border_color_dark="#1f2937",
    block_border_width="1px",
    block_shadow="0 1px 2px rgba(15, 23, 42, .04)",
    block_radius="16px",
    border_color_primary="#e6e9f0",
    border_color_primary_dark="#1f2937",
    input_background_fill="#ffffff",
    input_background_fill_dark="#0f172a",
    input_border_color="#dfe3ec",
    input_border_color_dark="#334155",
    input_border_color_focus="#6366f1",
    input_shadow_focus="0 0 0 3px rgba(99, 102, 241, .18)",
    input_radius="14px",
    button_large_radius="14px",
    button_small_radius="999px",
    button_primary_background_fill="#4f46e5",
    button_primary_background_fill_hover="#4338ca",
    button_primary_text_color="#ffffff",
    button_secondary_background_fill="#ffffff",
    button_secondary_background_fill_dark="#111827",
    button_secondary_background_fill_hover="#f1f3f9",
    button_secondary_background_fill_hover_dark="#1f2937",
    button_secondary_border_color="#dfe3ec",
    button_secondary_border_color_dark="#334155",
    button_secondary_text_color="#1e293b",
    button_secondary_text_color_dark="#e2e8f0",
    checkbox_label_background_fill="transparent",
    checkbox_label_border_width="0px",
)

CSS = """
:root { --cb-accent: #4f46e5; --cb-accent-soft: #eef2ff; --cb-line: #e6e9f0; --cb-muted: #64748b; }
.dark { --cb-accent-soft: rgba(99, 102, 241, .16); --cb-line: #1f2937; --cb-muted: #94a3b8; }

.gradio-container { max-width: 920px !important; margin: 0 auto !important; padding: 20px 16px 28px !important;
  font-feature-settings: "cv11", "ss01"; -webkit-font-smoothing: antialiased; }
footer { display: none !important; }

#header { margin-bottom: 4px; }
#header .cb-head { display: flex; align-items: flex-start; gap: 14px; }
#header .cb-logo { width: 44px; height: 44px; flex: none; }
#header .cb-title { font-size: 1.45rem; font-weight: 700; letter-spacing: -.02em; line-height: 1.2; margin: 0; }
#header .cb-sub { font-size: .95rem; color: var(--cb-muted); margin: 2px 0 0; line-height: 1.4; }
#header .cb-status { display: inline-flex; align-items: center; gap: 6px; margin-top: 8px; font-size: .8rem;
  font-weight: 500; padding: 3px 10px; border-radius: 999px; }
#header .cb-ok { color: #047857; background: #ecfdf5; }
.dark #header .cb-ok { color: #6ee7b7; background: rgba(16, 185, 129, .12); }
#header .cb-bad { color: #b91c1c; background: #fef2f2; }
.dark #header .cb-bad { color: #fca5a5; background: rgba(239, 68, 68, .12); }
#header .cb-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }
#header .cb-ok .cb-dot { background: #10b981; }
#header .cb-bad .cb-dot { background: #ef4444; }
#header .cb-fix { display: block; font-size: .8rem; color: var(--cb-muted); margin-top: 4px; }

#lang { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; margin-left: auto;
  align-self: flex-start; }
#lang .wrap { flex-wrap: nowrap; gap: 0; padding: 3px; border: 1px solid var(--cb-line); border-radius: 999px;
  background: var(--block-background-fill); }
#lang label { margin: 0 !important; padding: 6px 14px !important; border-radius: 999px !important;
  font-size: .85rem !important; font-weight: 500; border: 0 !important; box-shadow: none !important;
  background: transparent !important; cursor: pointer; }
#lang label.selected { background: var(--cb-accent) !important; color: #fff !important; }
#lang input[type=radio] { display: none; }

#chat { border-radius: 20px !important; min-height: 52vh; }
#chat .bubble-wrap { padding: 8px 6px; }
#chat .message-row { margin: 6px 0; }
#chat .message { font-size: .975rem; line-height: 1.6; }
#chat .bot-row .message { background: var(--block-background-fill) !important; border: 1px solid var(--cb-line) !important;
  border-radius: 4px 18px 18px 18px !important; box-shadow: 0 1px 2px rgba(15, 23, 42, .04); padding: 14px 18px !important; }
#chat .user-row .message { background: var(--cb-accent) !important; color: #fff !important; border: 0 !important;
  border-radius: 18px 4px 18px 18px !important; padding: 10px 16px !important; }
#chat .user-row .message * { color: #fff !important; }
#chat .message .message { border: 0 !important; background: transparent !important; box-shadow: none !important;
  padding: 0 !important; border-radius: 0 !important; }
#chat .top-panel { display: none !important; }
#chat .message-buttons { opacity: 0; transition: opacity .15s; }
#chat .message-wrap > *:hover + .message-buttons, #chat .message-buttons:hover { opacity: 1; }
#chat .avatar-container { width: 34px !important; height: 34px !important; }

#chat .message h4 { font-size: 1rem; font-weight: 650; margin: 2px 0 4px; letter-spacing: -.01em; }
#chat .message h3 { font-size: 1.1rem; font-weight: 700; margin: 0 0 8px; }
#chat .message p { margin: 6px 0; }
#chat .message sub { font-size: .78rem; color: var(--cb-muted); vertical-align: baseline; }
#chat .message hr { border: 0; border-top: 1px dashed var(--cb-line); margin: 14px 0; }
#chat .message ul { padding-left: 1.1rem; margin: 6px 0; }
#chat .message li { margin: 3px 0; }
#chat .message em { color: var(--cb-muted); }
#chat .message blockquote { margin: 10px 0; padding: 8px 12px; border: 0; border-left: 3px solid var(--cb-accent);
  background: var(--cb-accent-soft); border-radius: 0 10px 10px 0; }
#chat .message blockquote p { margin: 0; }
#chat .message table { border-collapse: separate; border-spacing: 0; width: auto; min-width: 60%; margin: 8px 0;
  font-size: .9rem; font-variant-numeric: tabular-nums; border: 1px solid var(--cb-line) !important;
  border-radius: 12px; overflow: hidden; display: table; padding: 0 !important; }
#chat .message th { background: color-mix(in srgb, var(--cb-line) 45%, transparent); font-weight: 600;
  font-size: .78rem; text-transform: uppercase; letter-spacing: .04em; color: var(--cb-muted); }
#chat .message th, #chat .message td { padding: 7px 12px !important; border: 0 !important;
  border-bottom: 1px solid var(--cb-line) !important; }
#chat .message th[align=right], #chat .message td[align=right] { text-align: right !important; white-space: nowrap; }
#chat .message th[align=left], #chat .message td[align=left] { text-align: left !important; }
#chat .message td a { white-space: nowrap; }
#chat .message tr:last-child td { border-bottom: 0 !important; }
#chat .message tbody tr:nth-child(even) td { background: color-mix(in srgb, var(--cb-line) 22%, transparent); }
#chat .message a { color: var(--cb-accent); text-decoration: none; font-weight: 500; }
#chat .message a:hover { text-decoration: underline; }
#chat .message code { font-size: .85em; padding: 1px 6px; border-radius: 6px;
  background: color-mix(in srgb, var(--cb-line) 55%, transparent); }

.cb-label { margin: 10px 2px 2px !important; }
.cb-label p, .cb-label { font-size: .8rem !important; font-weight: 600 !important; color: var(--cb-muted) !important;
  text-transform: uppercase; letter-spacing: .05em; }

.chips { flex-wrap: wrap !important; gap: 8px !important; }
.chips button { flex: 0 1 auto !important; min-width: 0 !important; width: auto !important; white-space: nowrap;
  font-size: .9rem !important; font-weight: 500 !important; padding: 8px 14px !important; border-radius: 999px !important;
  box-shadow: none !important; transition: background .15s, border-color .15s, transform .05s; }
.chips button:hover { border-color: var(--cb-accent) !important; color: var(--cb-accent) !important; }
.chips button:active { transform: translateY(1px); }
.examples button { font-size: .85rem !important; color: var(--cb-muted) !important; white-space: normal; text-align: left; }

#askrow { gap: 8px !important; align-items: stretch !important; margin-top: 6px; }
#ask { border: 0 !important; box-shadow: none !important; background: transparent !important; padding: 0 !important; }
#ask textarea { font-size: 1rem !important; line-height: 1.5 !important; padding: 13px 16px !important;
  border-radius: 14px !important; min-height: 50px; }
#send, #stop { min-height: 50px; font-size: .95rem !important; font-weight: 600 !important; border-radius: 14px !important; }

#toolbar { align-items: center !important; justify-content: space-between !important; gap: 14px !important;
  margin-top: 2px; flex-wrap: nowrap !important; }
#toolbar > #details, #toolbar > .form { margin-left: auto !important; flex: 0 0 auto !important;
  width: auto !important; border: 0 !important; background: transparent !important; }
#toolbar > * { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
#newchat { font-size: .85rem !important; }
#details, #details > * { border: 0 !important; background: transparent !important; box-shadow: none !important; }
#details label { font-size: .85rem !important; color: var(--cb-muted); }
#about { border-radius: 14px !important; }
#about .label-wrap span { font-size: .9rem; font-weight: 500; }
#disclaimer p { text-align: center; font-size: .78rem; color: var(--cb-muted); margin-top: 6px; }

@media (max-width: 640px) {
  .gradio-container { padding: 12px 10px 20px !important; }
  #topbar { flex-direction: column !important; gap: 10px !important; }
  #lang { margin-left: 0; }
  #header .cb-title { font-size: 1.25rem; }
  #header .cb-logo { width: 38px; height: 38px; }
  #chat { min-height: 46vh; }
  #chat .bot-row .message { padding: 12px 14px !important; }
  #chat .avatar-container { display: none !important; }
  #chat .message-row, #chat .message-row .flex-wrap, #chat .bot-row .message { max-width: 100% !important;
    width: 100% !important; margin-left: 0 !important; }
  #chat .user-row .message { max-width: 88% !important; margin-left: auto !important; width: auto !important; }
  #ask textarea { font-size: .95rem !important; }
  #chat .message table { font-size: .82rem; min-width: 100%; }
  #chat .message th, #chat .message td { padding: 6px 8px !important; }
  .chips button { flex: 1 1 calc(50% - 8px) !important; white-space: normal; }
  .examples button { flex: 1 1 100% !important; }
  #askrow { flex-wrap: wrap !important; }
  #askrow > #ask { flex: 1 1 100% !important; min-width: 100% !important; }
  #askrow > #send, #askrow > #stop { flex: 1 1 100% !important; }
}
"""
