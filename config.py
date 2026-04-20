"""
Configuration and constants for Agent-Augmented Strategic Reasoning Framework
"""

# Strategic sources
STRATEGIC_SOURCES = {
    'Machiavelli': 'The Prince - Realist political action, symbolic control, elite manipulation',
    'Sun Tzu': 'The Art of War - Minimal-effort victory, psychological leverage, deception',
    'Clausewitz': 'On War - War as continuation of politics, dialectics, uncertainty',
    'Liddell Hart': 'Strategy - Indirect approach, morale over material, flexibility',
    'Roger Martin': 'Playing to Win - Integrative thinking, meta-strategic reasoning'
}

# Eight primary thematic categories (from Section 4)
THEMATIC_TAXONOMY = {
    'Flexibility Under Uncertainty': ['Martin', 'Clausewitz', 'Liddell Hart'],
    'Narrative Control': ['Machiavelli', 'Martin'],
    'Indirect Maneuver': ['Sun Tzu', 'Liddell Hart'],
    'Timing and Tempo': ['Sun Tzu', 'Clausewitz', 'Martin', 'Liddell Hart'],
    'Resource Optimization': ['Sun Tzu', 'Martin'],
    'Structural Repositioning': ['Martin', 'Clausewitz'],
    'Coalition Management': ['Machiavelli', 'Martin'],
    'Crisis Transformation': ['Sun Tzu', 'Clausewitz', 'Machiavelli', 'Martin']
}

# Roger Martin's axioms (from Meta vs. FTC case study)
ROGER_MARTIN_AXIOMS = [
    {
        'id': 'martin_1',
        'text': 'If a competitor gains strength, then reposition your advantage.',
        'tags': ['Flexibility', 'ReversibleMoves'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_2',
        'text': 'If a rival\'s strength threatens your positioning, then redefine the game.',
        'tags': ['GameRedefinition', 'NarrativeControl'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_3',
        'text': 'If organizational limitations constrain you, then work around them innovatively.',
        'tags': ['Innovation', 'Resourcefulness'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_4',
        'text': 'If offensive timing is critical, then accelerate pre-emptive engagement.',
        'tags': ['Timing', 'Aggression'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_5',
        'text': 'If uncertainty prevents commitment, then deploy reversible moves.',
        'tags': ['Flexibility', 'RiskManagement'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_6',
        'text': 'If peripheral signals emerge, then test small adaptations.',
        'tags': ['Experimentation', 'AdaptiveDesign'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_7',
        'text': 'If you face a structural disadvantage, then shape the environment in your favour.',
        'tags': ['StructuralManipulation', 'Positioning'],
        'source': 'Roger Martin'
    },
    {
        'id': 'martin_8',
        'text': 'If crisis imposes constraints, then reframe the crisis as opportunity.',
        'tags': ['CrisisTransformation', 'NarrativeControl'],
        'source': 'Roger Martin'
    }
]

# Classical strategist axioms (cross-tradition synthesis)
CLASSICAL_AXIOMS = [
    {
        'id': 'machiavelli_1',
        'text': 'If your position is uncertain, then delay to gather advantage.',
        'tags': ['StrategicPause', 'PositionalStrength'],
        'source': 'Machiavelli'
    },
    {
        'id': 'liddell_hart_1',
        'text': 'If you lack resources, then prioritize flexibility.',
        'tags': ['Flexibility', 'ResourceConstraint'],
        'source': 'Liddell Hart'
    },
    {
        'id': 'sun_tzu_1',
        'text': 'If deception can prevent conflict, then use it early.',
        'tags': ['Deception', 'ConflictAvoidance'],
        'source': 'Sun Tzu'
    },
    {
        'id': 'clausewitz_1',
        'text': 'If fortune shifts against you, then reposition swiftly.',
        'tags': ['Adaptation', 'TemporalResponse'],
        'source': 'Clausewitz'
    }
]

# 6C Framework for scenario profiling
SIX_C_DIMENSIONS = {
    'OffensiveStrength': 'Capacity to initiate and press advantage',
    'DefensiveStrength': 'Capacity to resist and endure pressure',
    'RelationalCapacity': 'Ability to build and manage coalitions',
    'PotentialEnergy': 'Accumulated resources and optionality',
    'TemporalAvailability': 'Time window for strategic action',
    'ContextualFit': 'Alignment with environmental conditions'
}

# Meta vs. FTC scenario profile
META_FTC_SCENARIO = {
    'name': 'Meta vs. FTC Antitrust Investigation',
    'description': 'Meta confronts FTC antitrust scrutiny targeting acquisitions (Instagram, WhatsApp), market dominance, and systemic platform risks.',
    'dimensions': {
        'OffensiveStrength': 3.88,
        'DefensiveStrength': 4.42,
        'RelationalCapacity': 4.15,
        'PotentialEnergy': 4.90,
        'TemporalAvailability': 3.70,
        'ContextualFit': 4.55
    }
}

# Embedding model configuration
EMBEDDING_CONFIG = {
    'model': 'all-MiniLM-L6-v2',
    'dimensions': 384,
    'batch_size': 32
}

# LLM synthesis configuration
LLM_CONFIG = {
    'model': 'gpt-4',
    'temperature': 0.7,
    'max_tokens': 512,
    'top_p': 0.95
}

# Rhetorical framings
RHETORICAL_FRAMINGS = {
    'Dominant': {
        'tone': 'Confident, strategic, leadership-oriented',
        'emphasis': 'Strength, control, proactive positioning',
        'use_case': 'Market leadership, crisis management, investor communications'
    },
    'Contrarian': {
        'tone': 'Intellectual, subversive, unconventional',
        'emphasis': 'Challenging orthodoxy, differentiation, bold moves',
        'use_case': 'Challenger positions, innovation, disruption strategies'
    },
    'Minimalist': {
        'tone': 'Clear, essential, memorable',
        'emphasis': 'Core principles, simplicity, rapid decision-making',
        'use_case': 'Crisis situations, organizational cascade, executive briefs'
    }
}

# Evaluation thresholds
EVALUATION_CONFIG = {
    'coverage_threshold': 0.4,  # Cosine similarity threshold for axiom "reflection"
    'coherence_min': 0.3,        # Minimum sentence similarity for coherence
    'novelty_min': 0.4           # Minimum semantic divergence for novelty
}

# Product positioning for a marketable B2B use case
MARKET_POSITIONING = {
    'product_name': 'StrategyBrief',
    'one_liner': 'Turn complex business challenges into clear, actionable executive strategy briefs.',
    'primary_buyers': ['Founders', 'Strategy teams', 'Consultants', 'Product leaders'],
    'value_props': [
        'Ranks the strategic signals that matter most',
        'Shows how heuristics reinforce or conflict',
        'Generates a concise executive brief with a clear recommendation',
        'Exports outputs that can be shared internally as a memo or board note'
    ]
}

# Ready-to-use business scenarios for product demos and sales conversations
BUSINESS_SCENARIO_TEMPLATES = {
    'regulatory_challenge': {
        'name': 'Regulatory Challenge',
        'description': 'A growing company faces scrutiny from regulators, media, or policy stakeholders and needs a defensible response strategy.',
        'dimensions': {
            'OffensiveStrength': 3.4,
            'DefensiveStrength': 4.4,
            'RelationalCapacity': 4.1,
            'PotentialEnergy': 4.2,
            'TemporalAvailability': 3.1,
            'ContextualFit': 4.5
        }
    },
    'competitive_threat': {
        'name': 'Competitive Threat',
        'description': 'A direct competitor is moving fast, changing customer expectations, or pressuring the company’s positioning.',
        'dimensions': {
            'OffensiveStrength': 4.0,
            'DefensiveStrength': 3.4,
            'RelationalCapacity': 3.5,
            'PotentialEnergy': 4.0,
            'TemporalAvailability': 4.1,
            'ContextualFit': 3.8
        }
    },
    'go_to_market_decision': {
        'name': 'Go-To-Market Decision',
        'description': 'A team must decide where to focus limited resources across pricing, messaging, channels, and launch sequencing.',
        'dimensions': {
            'OffensiveStrength': 3.8,
            'DefensiveStrength': 3.2,
            'RelationalCapacity': 4.0,
            'PotentialEnergy': 4.3,
            'TemporalAvailability': 3.6,
            'ContextualFit': 4.0
        }
    }
}
