"""
Marketable CLI entrypoint for the Strategic Synthesis Copilot.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from config import (
    BUSINESS_SCENARIO_TEMPLATES,
    CLASSICAL_AXIOMS,
    MARKET_POSITIONING,
    ROGER_MARTIN_AXIOMS,
)
from main import AgentAugmentedReasoningPipeline
from output_formatter import ExecutiveBriefFormatter


def _clamp_dimension(value: float) -> float:
    return max(1.0, min(5.0, round(value, 2)))


def _infer_dimensions_from_context(context: str) -> dict:
    """Infer scenario dimensions from issue and follow-up context."""
    text = context.lower()

    dimensions = {
        'OffensiveStrength': 3.6,
        'DefensiveStrength': 3.8,
        'RelationalCapacity': 4.0,
        'PotentialEnergy': 4.1,
        'TemporalAvailability': 3.4,
        'ContextualFit': 4.0,
    }

    urgency_markers = ['urgent', 'immediately', 'asap', 'deadline', 'this quarter', 'short runway']
    risk_markers = ['competitor', 'pricing', 'churn', 'regulation', 'compliance', 'lawsuit', 'risk']
    growth_markers = ['launch', 'expansion', 'new market', 'growth', 'scale', 'partnership']
    stakeholder_markers = ['board', 'investor', 'customer', 'regulator', 'leadership', 'stakeholder']

    if any(marker in text for marker in urgency_markers):
        dimensions['TemporalAvailability'] -= 0.8
        dimensions['DefensiveStrength'] -= 0.2

    if any(marker in text for marker in risk_markers):
        dimensions['DefensiveStrength'] -= 0.45
        dimensions['ContextualFit'] -= 0.2

    if any(marker in text for marker in growth_markers):
        dimensions['PotentialEnergy'] += 0.35
        dimensions['OffensiveStrength'] += 0.2

    if any(marker in text for marker in stakeholder_markers):
        dimensions['RelationalCapacity'] += 0.25

    return {key: _clamp_dimension(value) for key, value in dimensions.items()}


def build_agentic_scenario(
    company: str,
    issue: str,
    goal: str,
    industry: str = '',
    constraints: str = '',
    timeline: str = '',
    stakeholders: str = '',
    risks: str = '',
    success_metric: str = '',
    context_excerpt: str = '',
) -> dict:
    """Build a richer scenario from company data and follow-up clarifications."""
    supplemental = [
        f'Industry: {industry}' if industry else '',
        f'Constraints: {constraints}' if constraints else '',
        f'Timeline: {timeline}' if timeline else '',
        f'Stakeholders: {stakeholders}' if stakeholders else '',
        f'Risks: {risks}' if risks else '',
        f'Success metric: {success_metric}' if success_metric else '',
        f'Uploaded context: {context_excerpt}' if context_excerpt else '',
    ]
    supplemental_text = '. '.join(item for item in supplemental if item)

    description = (
        f'{company} needs to address: {issue}. '
        f'Primary goal: {goal}. '
        f'{supplemental_text}'.strip()
    )

    dimensions = _infer_dimensions_from_context(description)

    return {
        'name': f'{company} - Strategic Brief',
        'description': description,
        'dimensions': dimensions,
    }


def build_custom_scenario(company: str, issue: str, goal: str) -> dict:
    return build_agentic_scenario(company=company, issue=issue, goal=goal)


def choose_scenario(args: argparse.Namespace) -> dict:
    if args.template:
        return BUSINESS_SCENARIO_TEMPLATES[args.template]
    if args.company and args.issue and args.goal:
        return build_custom_scenario(args.company, args.issue, args.goal)
    return BUSINESS_SCENARIO_TEMPLATES['competitive_threat']


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Strategic Synthesis Copilot')
    parser.add_argument('--template', choices=BUSINESS_SCENARIO_TEMPLATES.keys(), help='Use a prebuilt business scenario template')
    parser.add_argument('--company', help='Company or team name for a custom scenario')
    parser.add_argument('--issue', help='The strategic challenge to analyze')
    parser.add_argument('--goal', help='Desired outcome or decision objective')
    parser.add_argument('--framing', default='Dominant', choices=['Dominant', 'Contrarian', 'Minimalist'])
    parser.add_argument('--output-md', default='executive_brief.md', help='Path to write the markdown brief')
    parser.add_argument('--output-json', default='executive_brief.json', help='Path to write the raw JSON results')
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    api_key = os.getenv('OPENAI_API_KEY')

    print(f"{MARKET_POSITIONING['product_name']}")
    print(MARKET_POSITIONING['one_liner'])

    scenario = choose_scenario(args)
    axioms = ROGER_MARTIN_AXIOMS + CLASSICAL_AXIOMS

    pipeline = AgentAugmentedReasoningPipeline(api_key=api_key)
    results = pipeline.run_pipeline(
        scenario=scenario,
        axioms=axioms,
        framings=[args.framing, 'Contrarian', 'Minimalist'],
        verbose=True,
    )

    formatter = ExecutiveBriefFormatter()
    markdown = formatter.format_markdown_brief(results, framing=args.framing)

    md_path = Path(args.output_md)
    md_path.write_text(markdown, encoding='utf-8')

    pipeline.export_results(results, args.output_json)

    print('\nEXECUTIVE BRIEF\n')
    print(formatter.format_console_brief(results, framing=args.framing))
    print(f'\nSaved markdown brief to: {md_path.resolve()}')
    print(f'Saved JSON results to: {Path(args.output_json).resolve()}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())