"""
Executive brief formatting for a marketable B2B strategy copilot.
"""

from __future__ import annotations

from typing import Dict, Any, List


class ExecutiveBriefFormatter:
    """Render pipeline output as an executive-friendly decision brief."""

    def format_markdown_brief(self, results: Dict[str, Any], framing: str = 'Dominant') -> str:
        if framing not in results.get('synthesis_results', {}):
            framing = next(iter(results.get('synthesis_results', {})), None)
            if framing is None:
                return '# Executive Brief\n\nNo synthesis results available.'

        scenario = results['scenario']
        synthesis = results['synthesis_results'][framing]
        evaluation = results['evaluation_results'][framing]
        top_signals = results.get('stages', {}).get('activations', {}).get('top_heuristics', [])
        strong_pairs = results.get('stages', {}).get('interference', {}).get('strong_pairs_count', 0)

        lines: List[str] = []
        lines.append(f"# Executive Brief: {scenario['name']}")
        lines.append('')
        lines.append('## Decision Summary')
        lines.append(synthesis['narrative'])
        lines.append('')
        lines.append('## Recommendation')
        lines.append(synthesis['recommendation'])
        lines.append('')
        lines.append('## Why This Matters')
        lines.append(f"- Framing used: {framing}")
        lines.append(f"- Top heuristic signals: {len(top_signals)}")
        lines.append(f"- Strong reinforcing pairs found: {strong_pairs}")
        lines.append('')
        lines.append('## Top Signals')
        if top_signals:
            for signal in top_signals[:5]:
                lines.append(f"- {signal['axiom_id']}: {signal['amplitude']:.3f} — {signal['text']}...")
        else:
            lines.append('- No signals available')
        lines.append('')
        lines.append('## Quality Check')
        lines.append(f"- Coverage: {evaluation['coverage']:.3f}")
        lines.append(f"- Coherence: {evaluation['coherence']:.3f}")
        lines.append(f"- Novelty: {evaluation['novelty']:.3f}")
        lines.append('')
        lines.append('## Product Positioning')
        lines.append('This brief is designed for founders, strategy teams, and consultants who need a fast, defensible executive memo for a specific business situation.')
        return '\n'.join(lines)

    def format_console_brief(self, results: Dict[str, Any], framing: str = 'Dominant') -> str:
        markdown = self.format_markdown_brief(results, framing=framing)
        return markdown.replace('# ', '').replace('## ', '\n').strip()