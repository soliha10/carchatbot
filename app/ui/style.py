import gradio as gr

FONT = [gr.themes.GoogleFont("Inter"), "system-ui", "-apple-system", "Segoe UI", "Roboto", "Noto Sans",
        "sans-serif"]
FONT_MONO = [gr.themes.GoogleFont("JetBrains Mono"), "ui-monospace", "SFMono-Regular", "Menlo", "monospace"]

THEME = gr.themes.Base(
    primary_hue=gr.themes.colors.violet,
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
    input_border_color_focus="#8b5cf6",
    input_shadow_focus="0 0 0 3px rgba(139, 92, 246, .18)",
    input_radius="14px",
    button_large_radius="14px",
    button_small_radius="999px",
    button_primary_background_fill="#7c3aed",
    button_primary_background_fill_hover="#6d28d9",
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
:root { --cb-accent: #7c3aed; --cb-accent-soft: #f3efff; --cb-line: #e6e9f0; --cb-muted: #64748b;
  --cb-surface: #ffffff; --cb-page: #f7f8fb; }
.dark { --cb-accent: #a78bfa; --cb-accent-soft: rgba(139, 92, 246, .18); --cb-line: #1f2937; --cb-muted: #94a3b8;
  --cb-surface: #111827; --cb-page: #0b1020; }

html, body { height: 100%; overflow: hidden; }
.gradio-container { height: 100dvh !important; max-width: none !important; margin: 0 !important; padding: 0 !important;
  background: var(--cb-page) !important; -webkit-font-smoothing: antialiased; font-feature-settings: "cv11", "ss01"; }
.gradio-container > .main, .gradio-container .contain { height: 100%; padding: 0 !important; margin: 0 !important; }
.gradio-container .main > .wrap { padding: 0 !important; }
footer { display: none !important; }

#app { height: 100dvh; max-width: 860px; margin: 0 auto; padding: 0 16px !important; gap: 0 !important;
  display: flex !important; flex-direction: column !important; flex-wrap: nowrap !important; }

#topbar { flex: 0 0 auto !important; align-items: center !important; padding: 10px 0 4px 52px; min-height: 56px;
  flex-wrap: nowrap !important; }
#brand { flex: 1 1 auto !important; min-width: 0 !important; }
.cb-brand { display: flex; align-items: center; gap: 10px; }
.cb-logo { width: 30px; height: 30px; flex: none; }
.cb-name { font-size: 1.05rem; font-weight: 650; letter-spacing: -.01em; }
.cb-empty { font-size: .84rem; color: var(--cb-muted); padding: 4px 8px 8px; line-height: 1.4; }
@media (min-width: 768px) { #topbar { min-height: 16px; padding: 8px 0 0; } #brand { display: none !important; } }

#nav { background: var(--cb-surface) !important; border-right: 1px solid var(--cb-line) !important; }
#nav .sidebar-content, #nav > div { display: flex !important; flex-direction: column !important; height: 100% !important;
  gap: 6px !important; padding: 12px 12px 12px !important; }
#nav-brand { padding: 4px 6px 8px !important; }
#newchat { width: 100% !important; height: 40px; justify-content: flex-start !important; padding: 0 14px !important;
  font-size: .9rem !important; font-weight: 600 !important; border-radius: 12px !important; box-shadow: none !important;
  border: 1px solid var(--cb-line) !important; }
#newchat:hover { border-color: var(--cb-accent) !important; background: var(--cb-accent-soft) !important; }
.cb-section { font-size: .72rem; font-weight: 600; text-transform: uppercase; letter-spacing: .06em;
  color: var(--cb-muted); padding: 12px 8px 4px; }
#chats-label, #settings-label { padding: 0 !important; min-height: 0 !important; }

#history { flex: 1 1 auto !important; min-height: 0 !important; overflow-y: auto !important; padding: 0 !important;
  border: 0 !important; background: none !important; }
#history .wrap { display: flex !important; flex-direction: column !important; gap: 1px !important; }
#history label { margin: 0 !important; padding: 8px 10px !important; border: 0 !important; border-radius: 10px !important;
  background: transparent !important; box-shadow: none !important; cursor: pointer; font-size: .88rem !important;
  font-weight: 450 !important; width: 100% !important; transition: background .12s; }
#history label span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; margin: 0 !important; }
#history label:hover { background: color-mix(in srgb, var(--cb-line) 55%, transparent) !important; }
#history label.selected { background: var(--cb-accent-soft) !important; color: var(--cb-accent) !important;
  font-weight: 600 !important; }
#history input[type=radio] { position: absolute !important; opacity: 0 !important; width: 0 !important; height: 0 !important; }
#history [data-testid="block-info"], #history .info { font-size: .82rem; color: var(--cb-muted); padding: 6px 8px; }

#nav-bottom { flex: 0 0 auto !important; margin-top: auto !important; gap: 8px !important; border-top: 1px solid var(--cb-line);
  padding-top: 4px !important; }
#lang { width: 100% !important; }
#lang .wrap { display: grid !important; grid-template-columns: repeat(3, 1fr); gap: 2px !important; padding: 3px !important;
  border: 1px solid var(--cb-line) !important; border-radius: 12px !important; background: var(--cb-page) !important; }
#lang label { margin: 0 !important; height: 32px !important; padding: 0 !important; width: auto !important;
  display: flex !important; align-items: center !important; justify-content: center !important;
  border: 0 !important; border-radius: 9px !important; background: transparent !important; box-shadow: none !important;
  cursor: pointer; font-size: 1.15rem !important; line-height: 1 !important; filter: grayscale(.35); opacity: .7;
  transition: background .15s, opacity .15s, filter .15s; }
#lang label:hover { opacity: 1; filter: none; }
#lang label.selected { opacity: 1; filter: none; background: var(--cb-surface) !important;
  box-shadow: inset 0 0 0 1.5px var(--cb-accent) !important; }
#lang input[type=radio] { position: absolute !important; opacity: 0 !important; width: 0 !important; height: 0 !important; }
#lang label span { margin: 0 !important; }
#details { border: 0 !important; box-shadow: none !important; padding: 2px 6px !important; background: none !important; }
#details label { font-size: .86rem !important; }
#delete-chat { justify-content: flex-start !important; border: 0 !important; box-shadow: none !important;
  background: transparent !important; color: #dc2626 !important; font-size: .86rem !important; padding: 6px 8px !important; }
#delete-chat:hover { background: rgba(220, 38, 38, .08) !important; }
#about-box { border: 0 !important; box-shadow: none !important; background: none !important; padding: 0 !important; }
#about-box > button { font-size: .86rem !important; font-weight: 500 !important; padding: 6px 8px !important; }
#about { font-size: .84rem; color: var(--cb-muted); padding: 0 8px; }

#account { padding: 0 !important; border: 0 !important; background: none !important; margin-top: 4px; }
.cb-account { display: flex; align-items: center; gap: 10px; padding: 8px; border-radius: 12px;
  transition: background .12s; }
.cb-account:hover { background: color-mix(in srgb, var(--cb-line) 55%, transparent); }
.cb-avatar { flex: 0 0 auto; width: 34px; height: 34px; border-radius: 50%; display: inline-flex; align-items: center;
  justify-content: center; background: linear-gradient(135deg, #8b5cf6, #6d28d9); color: #fff; font-weight: 700;
  font-size: .95rem; }
.cb-who { display: flex; flex-direction: column; min-width: 0; flex: 1; line-height: 1.25; }
.cb-who b { font-size: .9rem; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cb-who small { color: var(--cb-muted); font-size: .74rem; }
.cb-logout { flex: 0 0 auto; width: 34px; height: 34px; display: inline-flex; align-items: center; justify-content: center;
  border-radius: 10px; color: var(--cb-muted) !important; }
.cb-logout:hover { color: #dc2626 !important; background: rgba(220, 38, 38, .08); }

#alert { flex: 0 0 auto !important; }
#alert:empty, #alert .prose:empty { display: none !important; }
.cb-alert { display: flex; flex-wrap: wrap; gap: 4px 10px; align-items: center; font-size: .85rem; padding: 10px 14px;
  border-radius: 12px; color: #991b1b; background: #fef2f2; border: 1px solid #fecaca; margin-bottom: 8px; }
.cb-alert span { color: var(--cb-muted); }
.dark .cb-alert { color: #fca5a5; background: rgba(239, 68, 68, .1); border-color: rgba(239, 68, 68, .25); }

#chat { flex: 1 1 auto !important; min-height: 0 !important; height: auto !important; border: 0 !important;
  background: transparent !important; box-shadow: none !important; border-radius: 0 !important; }
#chat .bubble-wrap { padding: 8px 0 16px; background: transparent !important; }
#chat .message-row { margin: 10px 0; }
#chat .message { font-size: .975rem; line-height: 1.65; }
#chat .bot-row .message { background: transparent !important; border: 0 !important; box-shadow: none !important;
  padding: 2px 4px !important; max-width: 100% !important; }
#chat .user-row .message { background: var(--cb-accent-soft) !important; color: inherit !important; border: 0 !important;
  border-radius: 18px !important; padding: 10px 16px !important; max-width: 80%; }
#chat .message .message { border: 0 !important; background: transparent !important; box-shadow: none !important;
  padding: 0 !important; border-radius: 0 !important; }
#chat .top-panel { display: none !important; }
#chat .message-buttons { opacity: 0; transition: opacity .15s; }
#chat .message-wrap > *:hover + .message-buttons, #chat .message-buttons:hover { opacity: 1; }
#chat .avatar-container { width: 30px !important; height: 30px !important; border: 0 !important; padding: 0 !important; }

#chat .placeholder-content, #chat .placeholder { display: flex; flex-direction: column; justify-content: center; }
#chat .placeholder h2 { font-size: 1.75rem; font-weight: 650; letter-spacing: -.02em; margin: 0 0 6px;
  text-align: center; }
#chat .placeholder p { text-align: center; color: var(--cb-muted); margin: 0; font-size: 1rem; }
#chat .examples { display: grid !important; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 10px;
  max-width: 820px; margin: 28px auto 8px !important; }
#chat .example { border: 1px solid var(--cb-line) !important; border-radius: 14px !important;
  background: var(--cb-surface) !important; padding: 12px 14px !important; text-align: left; min-height: 56px;
  box-shadow: none !important; transition: border-color .15s, background .15s, transform .05s; }
#chat .example:hover { border-color: var(--cb-accent) !important; background: var(--cb-accent-soft) !important; }
#chat .example:active { transform: translateY(1px); }
#chat .example-display-text, #chat .example-text { font-size: .9rem !important; font-weight: 500; }

#chat .message h4 { font-size: 1rem; font-weight: 650; margin: 2px 0 4px; letter-spacing: -.01em; }
#chat .message h3 { font-size: 1.1rem; font-weight: 700; margin: 0 0 8px; }
#chat .message p { margin: 6px 0; }
#chat .message sub { font-size: .78rem; color: var(--cb-muted); vertical-align: baseline; }
#chat .message hr { border: 0; border-top: 1px solid var(--cb-line); margin: 16px 0; }
#chat .message ul { padding-left: 1.1rem; margin: 6px 0; }
#chat .message li { margin: 3px 0; }
#chat .message em { color: var(--cb-muted); }
#chat .message blockquote { margin: 10px 0; padding: 8px 12px; border: 0; border-left: 3px solid var(--cb-accent);
  background: var(--cb-accent-soft); border-radius: 0 10px 10px 0; }
#chat .message blockquote p { margin: 0; }
#chat .message table { border-collapse: separate; border-spacing: 0; width: auto; min-width: 60%; margin: 8px 0;
  font-size: .9rem; font-variant-numeric: tabular-nums; border: 1px solid var(--cb-line) !important;
  border-radius: 12px; overflow: hidden; display: table; padding: 0 !important; background: var(--cb-surface); }
#chat .message th { background: color-mix(in srgb, var(--cb-line) 45%, transparent); font-weight: 600;
  font-size: .76rem; text-transform: uppercase; letter-spacing: .04em; color: var(--cb-muted); }
#chat .message th, #chat .message td { padding: 7px 12px !important; border: 0 !important;
  border-bottom: 1px solid var(--cb-line) !important; }
#chat .message th[align=right], #chat .message td[align=right] { text-align: right !important; white-space: nowrap; }
#chat .message th[align=left], #chat .message td[align=left] { text-align: left !important; }
#chat .message td a { white-space: nowrap; }
#chat .message td:nth-last-child(2) { white-space: nowrap; }
#chat .message img { display: block; width: 100%; max-width: 380px; height: auto; aspect-ratio: 16 / 10;
  object-fit: cover; border-radius: 14px; border: 1px solid var(--cb-line); margin: 10px 0 2px; background: var(--cb-line); }
#chat .message p:has(> img) { margin-bottom: 0; }
#chat .message p:has(> img) + p { margin-top: 2px; }
#chat .message td[align=left] { color: var(--cb-accent); letter-spacing: -1px; }
#chat .message tr:last-child td { border-bottom: 0 !important; }
#chat .message tbody tr:nth-child(even) td { background: color-mix(in srgb, var(--cb-line) 22%, transparent); }
#chat .message a { color: var(--cb-accent); text-decoration: none; font-weight: 500; }
#chat .message a:hover { text-decoration: underline; }
#chat .message code { font-size: .85em; padding: 1px 6px; border-radius: 6px;
  background: color-mix(in srgb, var(--cb-line) 55%, transparent); }

#ask { flex: 0 0 auto !important; margin-top: 4px; border: 1px solid var(--cb-line) !important;
  border-radius: 22px !important; background: var(--cb-surface) !important; padding: 6px 6px 6px 16px !important;
  box-shadow: 0 4px 24px rgba(15, 23, 42, .06) !important; transition: border-color .15s, box-shadow .15s; }
#ask:focus-within { border-color: var(--cb-accent) !important; box-shadow: 0 0 0 4px rgba(139, 92, 246, .14) !important; }
#ask textarea { border: 0 !important; box-shadow: none !important; background: transparent !important;
  font-size: 1rem !important; line-height: 1.5 !important; padding: 8px 0 !important; min-height: 24px; resize: none; }
#ask button { width: 38px !important; height: 38px !important; min-width: 38px !important; border-radius: 50% !important;
  background: var(--cb-accent) !important; color: #fff !important; border: 0 !important; align-self: flex-end; }
#ask button:disabled { opacity: .35; }
#ask button svg { width: 18px; height: 18px; }

#chat .message .cb-agents { font-size: .85rem; color: var(--cb-muted); }
#chat .cb-loader { position: relative; display: inline-block; width: 96px; height: 30px; vertical-align: middle; }
#chat .cb-road { position: absolute; display: block; left: 0; width: 96px; bottom: 2px; height: 3px; opacity: .6;
  background-image: linear-gradient(90deg, #8b5cf6 55%, transparent 55%); background-size: 18px 3px;
  background-repeat: repeat-x; animation: cb-road .45s linear infinite; }
#chat .cb-car { position: absolute; left: 34px; bottom: 5px; font-size: 22px; line-height: 1; display: inline-block;
  transform: scaleX(-1); animation: cb-bounce .3s ease-in-out infinite alternate; }
#chat .cb-dust { position: absolute; display: block; left: 22px; bottom: 7px; width: 6px; height: 6px; border-radius: 50%;
  background: var(--cb-muted); opacity: 0; animation: cb-dust .6s ease-out infinite; }
@keyframes cb-road { from { background-position: 0 0; } to { background-position: -18px 0; } }
@keyframes cb-bounce { from { transform: scaleX(-1) translateY(0); } to { transform: scaleX(-1) translateY(-2px); } }
@keyframes cb-dust { 0% { opacity: .45; transform: translateX(0) scale(.6); }
  100% { opacity: 0; transform: translateX(-18px) scale(1.4); } }
@media (prefers-reduced-motion: reduce) { #chat .cb-road, #chat .cb-car, #chat .cb-dust { animation: none; } }
#disclaimer { flex: 0 0 auto !important; padding: 6px 0 12px; min-height: 0 !important; }
#disclaimer p { text-align: center; margin: 0; }
#disclaimer sub { font-size: .75rem; color: var(--cb-muted); }

.sidebar .toggle-button { z-index: 60; border-radius: 10px !important; }

@media (max-width: 640px) {
  #app { padding: 0 10px !important; }
  #chat .avatar-container { display: none !important; }
  #chat .user-row .message { max-width: 88%; }
  #chat .message table { font-size: .82rem; min-width: 100%; }
  #chat .message th, #chat .message td { padding: 6px 8px !important; }
  #chat .placeholder h2 { font-size: 1.4rem; }
  #chat .examples { grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 18px !important; }
  #chat .example:last-child:nth-child(odd) { grid-column: 1 / -1; }
  #chat .example { padding: 10px !important; min-height: 52px; }
}
"""
