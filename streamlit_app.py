"""
Streamlit web app for the Strategic Synthesis Copilot.
This is the deployable end-user interface.
"""

from __future__ import annotations

import json
from datetime import datetime

import streamlit as st

from app import build_agentic_scenario
from config import (
    CLASSICAL_AXIOMS,
    MARKET_POSITIONING,
    ROGER_MARTIN_AXIOMS,
)
from main import AgentAugmentedReasoningPipeline
from output_formatter import ExecutiveBriefFormatter


st.set_page_config(
    page_title='StrategyBrief - Executive Strategy in Minutes',
    page_icon='📊',
    layout='wide',
    initial_sidebar_state='expanded',
)


def apply_styles() -> None:
    st.markdown(
        """
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
        <style>
            :root {
                --sb-bg-1: #f8fafc;
                --sb-bg-2: #e2e8f0;
                --sb-text-strong: #0f172a;
                --sb-text-muted: #475569;
                --sb-accent: #0f766e;
                --sb-accent-2: #0ea5e9;
                --sb-border: rgba(15, 23, 42, 0.12);
                --sb-card: rgba(255, 255, 255, 0.92);
            }
            .stApp {
                font-family: 'Manrope', sans-serif;
                background:
                    radial-gradient(circle at 15% 20%, rgba(14, 165, 233, 0.18), transparent 35%),
                    radial-gradient(circle at 90% 10%, rgba(15, 118, 110, 0.14), transparent 30%),
                    linear-gradient(165deg, var(--sb-bg-1) 0%, var(--sb-bg-2) 100%);
            }
            .block-container {
                padding-top: 2rem;
                max-width: 1220px;
            }
            .hero {
                position: relative;
                overflow: hidden;
                padding: 1.9rem 2rem 1.7rem 2rem;
                border-radius: 1.5rem;
                background: linear-gradient(125deg, #0f172a 0%, #1e293b 55%, #334155 100%);
                border: 1px solid rgba(148, 163, 184, 0.22);
                box-shadow: 0 25px 60px rgba(15, 23, 42, 0.24);
                margin-bottom: 1.2rem;
                color: #f8fafc;
            }
            .hero::before {
                content: '';
                position: absolute;
                inset: auto -80px -120px auto;
                width: 300px;
                height: 300px;
                background: radial-gradient(circle, rgba(14, 165, 233, 0.4), transparent 60%);
                pointer-events: none;
            }
            .hero h1 {
                position: relative;
                margin-bottom: 0.45rem;
                font-size: 2.15rem;
                letter-spacing: -0.03em;
                color: #f8fafc;
            }
            .hero p {
                position: relative;
                margin-bottom: 0;
                max-width: 800px;
                color: #cbd5e1;
                font-size: 1rem;
                line-height: 1.55;
            }
            .hero-strip {
                margin-top: 1rem;
                display: inline-flex;
                align-items: center;
                gap: 0.6rem;
                background: rgba(15, 118, 110, 0.25);
                color: #ccfbf1;
                border: 1px solid rgba(153, 246, 228, 0.26);
                border-radius: 999px;
                padding: 0.36rem 0.75rem;
                font-size: 0.82rem;
                font-weight: 600;
            }
            .card {
                background: var(--sb-card);
                border: 1px solid var(--sb-border);
                border-radius: 1.15rem;
                padding: 1.2rem 1.15rem;
                box-shadow: 0 16px 30px rgba(15, 23, 42, 0.07);
                margin-bottom: 1.05rem;
                backdrop-filter: blur(3px);
            }
            .label {
                font-size: 0.76rem;
                font-weight: 800;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                color: #334155;
                margin-bottom: 0.5rem;
            }
            .value {
                font-size: 1rem;
                color: var(--sb-text-strong);
                line-height: 1.55;
            }
            .muted-note {
                font-size: 0.9rem;
                color: var(--sb-text-muted);
            }
            .stTextInput label,
            .stTextArea label,
            .stRadio label,
            .stFileUploader label {
                color: #0f172a !important;
                font-weight: 600 !important;
            }
            .stTextInput input,
            .stTextArea textarea {
                background: #ffffff !important;
                color: #0f172a !important;
                border: 1px solid rgba(148, 163, 184, 0.65) !important;
                border-radius: 0.8rem !important;
            }
            .stTextInput input:focus,
            .stTextArea textarea:focus {
                border-color: rgba(14, 165, 233, 0.85) !important;
                box-shadow: 0 0 0 0.2rem rgba(14, 165, 233, 0.15) !important;
            }
            .stTextInput input::placeholder,
            .stTextArea textarea::placeholder {
                color: #94a3b8 !important;
            }
            div[role="radiogroup"] label,
            div[role="radiogroup"] span {
                color: #0f172a !important;
                font-weight: 600 !important;
            }
            .stProgress > div > div > div {
                background: linear-gradient(90deg, var(--sb-accent) 0%, var(--sb-accent-2) 100%) !important;
            }
            .stButton > button {
                border-radius: 0.95rem !important;
                background: linear-gradient(125deg, #0f766e 0%, #0ea5e9 100%) !important;
                color: #ecfeff !important;
                border: none !important;
                font-weight: 700 !important;
                font-size: 1rem !important;
                min-height: 3.15rem !important;
                box-shadow: 0 14px 30px rgba(14, 116, 144, 0.35) !important;
                transition: transform 0.2s ease, box-shadow 0.2s ease;
            }
            .stButton > button:hover {
                transform: translateY(-1px);
                box-shadow: 0 18px 36px rgba(14, 116, 144, 0.45) !important;
            }
            .stMetric {
                background: rgba(255, 255, 255, 0.82);
                border: 1px solid var(--sb-border);
                border-radius: 0.9rem;
                padding: 0.5rem 0.4rem;
            }
            .stDownloadButton > button {
                border-radius: 0.75rem !important;
                border: 1px solid rgba(15, 23, 42, 0.18) !important;
            }
            .download-note {
                color: #334155;
                font-size: 0.92rem;
            }
            @media (max-width: 900px) {
                .hero h1 {
                    font-size: 1.75rem;
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def get_pipeline(api_key: str | None) -> AgentAugmentedReasoningPipeline:
    return AgentAugmentedReasoningPipeline(api_key=api_key or None)


def _extract_uploaded_context(uploaded_file) -> str:
    if uploaded_file is None:
        return ''

    try:
        raw_bytes = uploaded_file.getvalue()
    except Exception:
        return ''

    if not raw_bytes:
        return ''

    text = raw_bytes.decode('utf-8', errors='ignore')
    cleaned = ' '.join(text.split())
    return cleaned[:1200]


def _build_agent_questions(issue: str, goal: str, industry: str) -> list[str]:
    source = f'{issue} {goal} {industry}'.lower()
    questions = []

    if not any(token in source for token in ['timeline', 'deadline', 'quarter', 'month', 'week']):
        questions.append('What is the decision deadline or timeline?')
    if not any(token in source for token in ['budget', 'resource', 'team size', 'capacity']):
        questions.append('What budget or resource constraints do you have?')
    if not any(token in source for token in ['risk', 'regulatory', 'compliance', 'legal']):
        questions.append('What are the top risks if the strategy fails?')
    if not any(token in source for token in ['stakeholder', 'board', 'customer', 'investor']):
        questions.append('Which stakeholders must support this decision?')
    if not any(token in source for token in ['metric', 'kpi', 'success', 'outcome']):
        questions.append('How will you measure success in 30-90 days?')

    return questions[:4]


def _compute_readiness_score(values: list[str]) -> int:
    filled = sum(1 for value in values if value and value.strip())
    return int(round((filled / len(values)) * 100)) if values else 0


def download_artifacts(results: dict, markdown: str) -> None:
    st.download_button(
        'Download executive brief (.md)',
        markdown,
        file_name='executive_brief.md',
        mime='text/markdown',
        use_container_width=True,
    )
    st.download_button(
        'Download raw results (.json)',
        json.dumps(results, indent=2, default=str),
        file_name='executive_brief.json',
        mime='application/json',
        use_container_width=True,
    )


def main() -> None:
    apply_styles()

    st.markdown(
        f"""
        <div class="hero">
            <h1>StrategyBrief Intelligence Studio</h1>
            <p>{MARKET_POSITIONING['one_liner']}</p>
            <div class="hero-strip">Decision-grade strategy engine · Built for leadership teams</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_left, col_right = st.columns([1.02, 0.98], gap='large')

    with col_left:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">1. About your organization</div>', unsafe_allow_html=True)
        company = st.text_input('Company or team name', placeholder='Acme Corp', help='Your organization name')
        industry = st.text_input('Industry or sector', placeholder='SaaS / Healthcare / Manufacturing', help='What industry are you in?')
        
        st.markdown('<div class="label">2. Your strategic challenge</div>', unsafe_allow_html=True)
        issue = st.text_area(
            'What is the challenge or opportunity?',
            placeholder='A competitor just undercut pricing, key accounts are at risk, or we need to expand into a new market...',
            height=100,
            help='Describe the situation you need strategy clarity on.'
        )
        goal = st.text_input(
            'What is your desired outcome?',
            placeholder='Protect margin while retaining core accounts / Successfully launch in the new market',
            help='What do you want to achieve?'
        )

        with st.expander('Agent follow-up questions (recommended)', expanded=False):
            st.caption('Answering these improves the strategic brief quality.')
            questions = _build_agent_questions(issue, goal, industry)

            if questions:
                st.write('Based on your input, the assistant needs these clarifications:')
                for idx, question in enumerate(questions, start=1):
                    st.markdown(f"{idx}. {question}")
            else:
                st.write('Your input already contains strong context. You can still add more details below.')

            constraints = st.text_area('Constraints', placeholder='Budget limits, hiring freeze, limited engineering bandwidth...')
            timeline = st.text_input('Timeline', placeholder='Decision in 3 weeks; rollout in 90 days')
            stakeholders = st.text_input('Key stakeholders', placeholder='Board, CFO, Product leadership, top 10 customers')
            risks = st.text_area('Primary risks', placeholder='Price war, compliance risk, customer churn, execution delays...')
            success_metric = st.text_input('Success metric', placeholder='Reduce churn by 15% in 2 quarters')

        uploaded_context_file = st.file_uploader(
            'Upload supporting context (optional)',
            type=['txt', 'md', 'csv', 'json'],
            help='Upload notes, meeting summaries, or problem statements to improve context.'
        )
        context_excerpt = _extract_uploaded_context(uploaded_context_file)

        readiness_score = _compute_readiness_score([
            company,
            industry,
            issue,
            goal,
            constraints,
            timeline,
            stakeholders,
            risks,
            success_metric,
            context_excerpt,
        ])
        st.progress(readiness_score / 100.0, text=f'Analysis readiness: {readiness_score}%')
        if readiness_score < 50:
            st.caption('Add constraints, timeline, and stakeholder context for more grounded recommendations.')

        st.markdown('<div class="label">3. Analysis preference</div>', unsafe_allow_html=True)
        framing = st.radio('How should we frame the analysis?', ['Dominant', 'Contrarian', 'Minimalist'], horizontal=True)

        st.markdown('<div class="label">4. Optional: Enhanced synthesis</div>', unsafe_allow_html=True)
        api_key = st.text_input('OpenAI API key', type='password', help='Leave blank for offline analysis. With a key, synthesis quality improves.')
        st.caption('StrategyBrief works fully offline. An API key is optional and improves narrative quality.')

        st.markdown('<div class="label">5. Generate</div>', unsafe_allow_html=True)
        generate = st.button('Analyze and generate brief', type='primary', use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">Decision Intelligence Output</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="value">
                <strong>Executive brief</strong> with a clear recommendation tailored to your situation.<br>
                <strong>Strategic analysis</strong> showing which insights matter most.<br>
                <strong>Quality metrics</strong> (coverage, coherence, novelty).<br>
                <strong>Downloadable outputs</strong> in markdown and JSON formats.
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<div class="muted-note">Built for founders, strategy teams, and policy operators who need credible decisions fast.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">High-Impact Use Cases</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="value">
                <ul>
                    <li><strong>Competitive pressure:</strong> Defend accounts while protecting margin.</li>
                    <li><strong>Regulatory shifts:</strong> Respond fast with stakeholder-safe positioning.</li>
                    <li><strong>Go-to-market bets:</strong> Prioritize channels and initiatives under constraints.</li>
                    <li><strong>Board-level decisions:</strong> Build confidence with evidence-backed strategy.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    if generate:
        if not company or not issue or not goal:
            st.error('Please fill in company name, challenge, and desired outcome to proceed.')
            return

        scenario = build_agentic_scenario(
            company=company,
            issue=issue,
            goal=goal,
            industry=industry,
            constraints=constraints,
            timeline=timeline,
            stakeholders=stakeholders,
            risks=risks,
            success_metric=success_metric,
            context_excerpt=context_excerpt,
        )
        axioms = ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS
        pipeline = get_pipeline(api_key)

        with st.spinner('Generating the executive brief...'):
            results = pipeline.run_pipeline(
                scenario=scenario,
                axioms=axioms,
                framings=[framing, 'Contrarian', 'Minimalist'],
                verbose=False,
            )

        formatter = ExecutiveBriefFormatter()
        markdown = formatter.format_markdown_brief(results, framing=framing)

        st.success('Brief generated successfully.')

        top = results['synthesis_results'][framing]
        evaluation = results['evaluation_results'][framing]

        metric_a, metric_b, metric_c = st.columns(3)
        metric_a.metric('Coverage', f"{evaluation['coverage']:.3f}")
        metric_b.metric('Coherence', f"{evaluation['coherence']:.3f}")
        metric_c.metric('Novelty', f"{evaluation['novelty']:.3f}")

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">Executive brief</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="value">{top["narrative"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">Recommendation</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="value">{top["recommendation"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<div class="label">Top signals</div>', unsafe_allow_html=True)
        for signal in results['stages']['activations']['top_heuristics'][:5]:
            st.markdown(
                f"<div class='value'><strong>{signal['axiom_id']}</strong> · {signal['amplitude']:.3f} · {signal['text']}...</div>",
                unsafe_allow_html=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

        download_artifacts(results, markdown)

        st.markdown(
            f"<div class='download-note'>Generated at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>",
            unsafe_allow_html=True,
        )


if __name__ == '__main__':
    main()