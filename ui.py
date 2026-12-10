import streamlit as st


def load_css():
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at 8% 5%, rgba(67, 97, 238, .10), transparent 28%),
                linear-gradient(135deg, #f7f9ff 0%, #f4f6fb 100%);
        }
        .block-container { max-width: 1200px; padding-top: 2rem; }
        .section-kicker {
            color: #64748b; font-size: .72rem; font-weight: 800;
            letter-spacing: .14em; margin-bottom: .45rem;
        }
        .muted { color: #64748b; font-size: .92rem; }
        .counter {
            color: #64748b; text-align: right; font-size: .78rem;
            margin-top: -.5rem; margin-bottom: .8rem;
        }
        .preview-card {
            background: rgba(255,255,255,.88); border: 1px solid #e2e8f0;
            border-radius: 18px; padding: 1.4rem; min-height: 245px;
            box-shadow: 0 12px 32px rgba(15, 23, 42, .05);
        }
        .language-pill {
            display: inline-block; border-radius: 999px; padding: .35rem .75rem;
            background: #eef2ff; color: #4338ca; font-size: .78rem;
            font-weight: 700; margin-bottom: 1rem;
        }
        .voice-name { color: #0f172a; font-size: 1.55rem; font-weight: 800; }
        .wave {
            color: #4f46e5; font-size: 1.2rem; letter-spacing: .18rem;
            margin: 1.7rem 0 1rem; overflow-wrap: anywhere;
        }
        div[data-testid="stTextArea"] textarea { border-radius: 12px; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header():
    st.markdown(
        """
        <div style="padding: .4rem 0 1.2rem 0;">
          <div style="font-size:.8rem;letter-spacing:.16em;font-weight:800;color:#4f46e5;">
            VOXBRIDGE STUDIO
          </div>
          <h1 style="margin:.25rem 0;font-size:2.35rem;color:#0f172a;">
            Speak across languages.
          </h1>
          <p style="margin:0;color:#64748b;font-size:1rem;">
            Turn an English message into a translated, natural-sounding voice note.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
