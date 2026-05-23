"""Phase 55: Quant Learning OS Builder.

Automates the creation of folders, markdown notes, indices, and integration
with the Hermes Graph Intelligence pipeline.
"""

from __future__ import annotations

import datetime
import json
import re
from pathlib import Path

# Paths import (from same folder)
from hermes_paths import OBSIDIAN_VAULT, HERMES

# Output paths
QUANT_LEARNING_DIR = OBSIDIAN_VAULT / "55_QUANT_LEARNING_OS"
OUTPUT_DIR = HERMES / "outputs" / "quant_learning"
MASTER_INDEX_FILE = OBSIDIAN_VAULT / "90_MASTER_INDEX" / "MASTER_QUANT_OS_INDEX.md"

# List of all 12 modules
MODULES = [
    ("01_MARKET_MICROSTRUCTURE", "Market Microstructure"),
    ("02_INVENTORY_MODELS", "Inventory Models"),
    ("03_REPLAY_INTELLIGENCE", "Replay Intelligence"),
    ("04_PREDICTION_MARKETS", "Prediction Markets"),
    ("05_CROSS_VENUE", "Cross Venue"),
    ("06_WEATHER_MARKETS", "Weather Markets"),
    ("07_EXECUTION", "Execution"),
    ("08_FAIR_VALUE", "Fair Value"),
    ("09_REGIME_MODELS", "Regime Models"),
    ("10_PAPERS", "Papers"),
    ("11_FORMULAS", "Formulas"),
    ("12_FRONTIER_RESEARCH", "Frontier Research"),
]

# Core concepts that are always linked
CORE_LINKS = ["Replay", "Inventory", "Lifecycle"]

# Related frontiers/entities mappings for linking
FRONTIERS_ENTITIES_MAP = {
    # 01
    "order_book_imbalance": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "micro_price": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "queue_priority": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "fill_quality": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "order_flow_toxicity": ["ENTITY_EV_BLINDNESS", "FRONTIER_EV_BLINDNESS"],
    "market_impact": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    # 02
    "avellaneda_stoikov": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "glft": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "reservation_price": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "inventory_skew": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "inventory_risk": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "hawkes_inventory": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    # 03
    "replay_starvation": ["ENTITY_REPLAY_STARVATION", "FRONTIER_CONTINUITY_GAPS"],
    "continuity_drift": ["ENTITY_REPLAY_STARVATION", "FRONTIER_CONTINUITY_GAPS"],
    "lifecycle_timing": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "replay_continuity": ["ENTITY_REPLAY_STARVATION", "FRONTIER_CONTINUITY_GAPS"],
    "replay_analytics": ["ENTITY_REPLAY_STARVATION", "FRONTIER_CONTINUITY_GAPS"],
    "market_open_behavior": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "preload_timing": ["ENTITY_REPLAY_STARVATION", "FRONTIER_CONTINUITY_GAPS"],
    # 04
    "resolver_risk": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "probability_drift": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "near_resolution": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "prediction_market_liquidity": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "resolver_delay": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    # 05
    "kalshi_vs_polymarket": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "relative_value": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "cointegration": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "ou_mean_reversion": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    # 06
    "noaa": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "source_lag": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "forecast_disagreement": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "station_timing": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "weather_fair_value": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    # 07
    "execution_latency": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "partial_fill_risk": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    # 08
    "fair_value": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "dynamic_fair_value_curve": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    "cross_venue_fair_value": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
    # 09
    "volatility_regime": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "trend_regime": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "liquidity_regime": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "session_intelligence": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "market_personality": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    # 11 (Formulas)
    "obi": ["ENTITY_LIFECYCLE_FRACTURE", "FRONTIER_LIFECYCLE_TIMING"],
    "microprice": ["ENTITY_OBSERVABILITY_GAP", "FRONTIER_OBSERVABILITY"],
    "hawkes_process": ["ENTITY_CONTRADICTION_PRESSURE", "FRONTIER_CONTRADICTION_PRESSURE"],
}

# Add default cross-venue / microstructure related synthesis/frontiers
SYNTHESIS_LINKS = [
    "52_NOVEL_SYNTHESIS/NOVEL-SYNTH-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d|Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER",
    "52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f|Novel Synthesis: BLINDNESS_CONTINUITY_DRIFT",
    "52_NOVEL_SYNTHESIS/NOVEL-SYNTH-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5|Novel Synthesis: BLINDNESS_CONTINUITY_FRACTURE",
    "53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-ARCHITECTURE_BLINDNESS_CLUSTER-b2151443b13d|Emergent Frontier: Novel Synthesis: ARCHITECTURE_BLINDNESS_CLUSTER",
    "53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_DRIFT-8c15e8350b9f|Emergent Frontier: Novel Synthesis: BLINDNESS_CONTINUITY_DRIFT",
    "53_EMERGENT_FRONTIERS/EMERGENT-FRONTIER-BLINDNESS_CONTINUITY_FRACTURE-01a561e2c5a5|Emergent Frontier: Novel Synthesis: BLINDNESS_CONTINUITY_FRACTURE",
    "53_GRAPH_INTELLIGENCE/GRAPH_INTELLIGENCE_INDEX|Graph Intelligence Index",
    "04_REPLAY/REPLAY_RESULT_INDEX|Replay Result Index",
    "05_LIFECYCLE/LIFECYCLE_INTELLIGENCE|Lifecycle Intelligence",
]

# Concept templates data
CONCEPTS_DATA = {
    # 01_MARKET_MICROSTRUCTURE
    "order_book_imbalance": {
        "title": "Order Book Imbalance",
        "summary": "Measures the volume asymmetry between the buy and sell sides at the top of the limit order book.",
        "why_it_matters": "Provides a strong short-term indicator of immediate price direction and buying/selling pressure.",
        "formula": "$$OBI_t = \\frac{V^b_t - V^a_t}{V^b_t + V^a_t}$$ where $V^b_t$ and $V^a_t$ represent the volumes available at the best bid and ask at time $t$, respectively.",
        "open_questions": [
            "How does latency impact the predictive power of OBI in decentralized exchanges?",
            "What is the decay rate of OBI information across different token pools?"
        ]
    },
    "micro_price": {
        "title": "Micro Price",
        "summary": "An adjustment to the mid-price that weights the best bid and ask prices by their opposite volumes to predict short-term price movements.",
        "why_it_matters": "Reduces noise in high-frequency spread estimations and improves execution queue placement.",
        "formula": "$$P_{micro} = \\frac{V^b P^a + V^a P^b}{V^b + V^a}$$ where $P^b, P^a$ are bid/ask prices and $V^b, V^a$ are their volumes.",
        "open_questions": [
            "Does the micro price outperform traditional mid-price in gas-constrained environments?",
            "How should the formula adjust for multi-level order book depth?"
        ]
    },
    "queue_priority": {
        "title": "Queue Priority",
        "summary": "The relative position of a limit order within the exchange matching engine's queue at a specific price tick.",
        "why_it_matters": "Directly impacts fill probability and execution latency, particularly in FIFO-based venues.",
        "formula": "Probability of execution $P(fill | k)$ where $k$ is the queue position. Position decays as transactions occur ahead of the order.",
        "open_questions": [
            "How do we estimate our queue position in venues without public order-level event logs?",
            "What is the optimal cancellation threshold when queue position degrades?"
        ]
    },
    "fill_quality": {
        "title": "Fill Quality",
        "summary": "Expost evaluation of execution slippage, latency, and toxic selection for filled limit and market orders.",
        "why_it_matters": "Ensures execution engines do not consistently fill orders just before adverse price movements.",
        "formula": "$$Slippage = P_{fill} - P_{arrival}$$ (adjusted for buy/sell direction). Positive values indicate decay in execution efficiency.",
        "open_questions": [
            "How do we separate structural market drift from execution latency in fill quality metrics?",
            "Which venues show the lowest adverse selection rates for passive market makers?"
        ]
    },
    "order_flow_toxicity": {
        "title": "Order Flow Toxicity",
        "summary": "The risk of executing against informed traders who possess superior short-term information.",
        "why_it_matters": "High toxicity leads to severe inventory losses for market makers due to adverse selection.",
        "formula": "Measured via Volume-Synchronized Probability of Toxicity (VPIN): $$VPIN = \\frac{\\sum_{\\tau=1}^N |V_\\tau^B - V_\\tau^S|}{N \\cdot V}$$",
        "open_questions": [
            "Can VPIN be computed reliably on prediction venues with sparse transaction densities?",
            "What thresholds of toxicity should trigger automated quote widening?"
        ]
    },
    "market_impact": {
        "title": "Market Impact",
        "summary": "The directional price movement caused by executing a specific order size relative to average volume.",
        "why_it_matters": "Determines the optimal execution rate and sizing for large portfolio rebalancing or arbitrage trades.",
        "formula": "Square-root impact model: $$I = Y \\cdot \\sigma \\cdot \\sqrt{\\frac{Q}{V_{adv}}}$$ where $Q$ is order size, $V_{adv}$ is daily volume, and $\\sigma$ is daily volatility.",
        "open_questions": [
            "Does market impact on prediction markets decay faster or slower than in traditional equity markets?",
            "How does cross-venue quoting affect local venue market impact?"
        ]
    },

    # 02_INVENTORY_MODELS
    "avellaneda_stoikov": {
        "title": "Avellaneda Stoikov Model",
        "summary": "A foundational utility-maximization framework for market makers that adjusts quotes dynamically to control inventory risk.",
        "why_it_matters": "Prevents runaway inventory accumulation by skewing bid/ask spreads based on position distance from target.",
        "formula": "Reservation price: $$R(s, q, t) = s - q \\gamma \\sigma^2 (T - t)$$\nOptimal spread: $$s^*(s, q, t) = \\delta^a + \\delta^b = \\frac{2}{\\gamma} \\ln\\left(1 + \\frac{\\gamma}{\\kappa}\\right)$$",
        "open_questions": [
            "How does the model perform when price volatility $\\sigma$ is non-constant and regime-dependent?",
            "What is the empirical estimation process for the order arrival parameter $\\kappa$?"
        ]
    },
    "glft": {
        "title": "Guéant, Tapia, and Lehalle (GLFT) Model",
        "summary": "An extension of the Avellaneda-Stoikov framework providing closed-form solutions for finite horizon optimal market making.",
        "why_it_matters": "Enables mathematically rigorous inventory controls without relying on heuristic approximations.",
        "formula": "Uses a Hamilton-Jacobi-Bellman (HJB) formulation to solve for optimal bid/ask spreads $\\delta^{a,*}$ and $\\delta^{b,*}$ under quadratic transaction costs.",
        "open_questions": [
            "How do execution constraints like tick size affect the GLFT theoretical spreads?",
            "Can GLFT handle jump-diffusion price processes?"
        ]
    },
    "reservation_price": {
        "title": "Reservation Price",
        "summary": "The subjective fair value of an asset to a market maker, adjusted for their current inventory exposure and risk tolerance.",
        "why_it_matters": "Acts as the anchor around which bid and ask quotes are centered, inducing inventory mean reversion.",
        "formula": "$$R(s, q, t) = s - q \\gamma \\sigma^2 (T - t)$$ where $s$ is mid-price, $q$ is inventory, $\\gamma$ is risk aversion, and $\\sigma$ is volatility.",
        "open_questions": [
            "How should reservation price adapt to multi-asset portfolios with high cointegration?",
            "What is the maximum risk parameter $\\gamma$ before quoting becomes non-competitive?"
        ]
    },
    "inventory_skew": {
        "title": "Inventory Skew",
        "summary": "The deliberate shift of bid and ask spreads away from the mid-price to encourage trades that reduce inventory variance.",
        "why_it_matters": "Protects capital by making inventory-reducing trades cheaper and inventory-increasing trades more expensive to counterparties.",
        "formula": "$$\\delta^a = R - s + \\frac{1}{\\gamma}\\ln\\left(1 + \\frac{\\gamma}{\\kappa}\\right)$$\n$$\\delta^b = s - R + \\frac{1}{\\gamma}\\ln\\left(1 + \\frac{\\gamma}{\\kappa}\\right)$$",
        "open_questions": [
            "Under what conditions does inventory skew fail to induce mean reversion (e.g., trend regimes)?",
            "What is the optimal asymmetry ratio for one-sided prediction contracts?"
        ]
    },
    "inventory_risk": {
        "title": "Inventory Risk",
        "summary": "The risk of financial loss due to unfavorable price movements while holding a long or short position in an asset.",
        "why_it_matters": "Market makers hold positions to provide liquidity, exposing their inventory to market drift and jump risk.",
        "formula": "Variance of inventory value over time horizon: $$Var(I_t \\cdot S_t)$$ where $I_t$ is inventory and $S_t$ is asset price.",
        "open_questions": [
            "How does inventory risk scale in prediction markets with a hard contract expiration date?",
            "Are hedging instruments available to mitigate prediction market inventory risk?"
        ]
    },
    "hawkes_inventory": {
        "title": "Hawkes Inventory Model",
        "summary": "Optimal inventory control models that incorporate self-exciting Hawkes processes to represent clusterings in order arrivals.",
        "why_it_matters": "Accounts for the empirical observation that order flow arrival is non-Poisson and highly clustered in time.",
        "formula": "Order intensity: $$\\lambda_t = \\mu + \\int_0^t \\alpha e^{-\\beta(t-s)} dN_s$$ where $\\mu$ is baseline intensity, $\\alpha$ is jump size, and $\\beta$ is decay rate.",
        "open_questions": [
            "What is the computational complexity of calibrating Hawkes parameters in real-time?",
            "How do clustered orders affect the optimal inventory recovery path?"
        ]
    },

    # 03_REPLAY_INTELLIGENCE
    "replay_starvation": {
        "title": "Replay Starvation",
        "summary": "A situation where a simulation or replay engine lacks incoming historical data points, halting execution or corrupting metrics.",
        "why_it_matters": "Causes artificial timing gaps, leading to incorrect validation of high-frequency strategies.",
        "formula": "$$Starvation\\_Gap = t_{current} - t_{last\\_update}$$ exceeding standard tick thresholds.",
        "open_questions": [
            "How can we dynamically pad missing timestamps without introducing backtesting bias?",
            "What are the indicators of silent data loss during replay runs?"
        ]
    },
    "continuity_drift": {
        "title": "Continuity Drift",
        "summary": "The progressive divergence of simulated strategy states from historical truth due to cumulative rounding or timing offsets.",
        "why_it_matters": "A high drift rate invalidates long-duration backtests and leads to false expectations of live strategy performance.",
        "formula": "$$Drift_T = \\sum_{t=1}^T |State^{Sim}_t - State^{Actual}_t|$$",
        "open_questions": [
            "What is the acceptable drift threshold for a 24-hour simulation cycle?",
            "Does state synchronization at fixed intervals eliminate or merely mask drift?"
        ]
    },
    "lifecycle_timing": {
        "title": "Lifecycle Timing",
        "summary": "The temporal analysis of the phases of a prediction contract, from creation, trading, resolution, to final settlement.",
        "why_it_matters": "Identifies high-leverage entry and exit points, particularly close to resolution when volatility peaks.",
        "formula": "$$\\tau_{remaining} = T_{resolution} - t_{current}$$ which parameters the decay of time value and pricing curves.",
        "open_questions": [
            "How does contract lifecycle timing correlate with market maker spread compression?",
            "What are the typical volume distributions across different phases of the lifecycle?"
        ]
    },
    "replay_continuity": {
        "title": "Replay Continuity",
        "summary": "The property of a backtesting system to accurately preserve the sequence, timing, and dependency of historical order books.",
        "why_it_matters": "Required to ensure that order placement and queue position simulations are realistic and verifiable.",
        "formula": "$$Continuity = \\prod_{i=1}^N \\mathbb{I}(t_i > t_{i-1})$$ where $t_i$ represents the timestamp of the $i$-th event.",
        "open_questions": [
            "How do we handle multi-feed synchronization without violating event causality?",
            "What is the maximum latency tolerance for continuous replay engines?"
        ]
    },
    "replay_analytics": {
        "title": "Replay Analytics",
        "summary": "The statistical suite used to analyze backtest runs for behavioral patterns, tail risk, and execution realism.",
        "why_it_matters": "Distinguishes lucky runs from robust strategies, preventing overfitting.",
        "formula": "Standard performance ratios (Sharpe, Sortino, Drawdown) mapped against simulated latency parameters.",
        "open_questions": [
            "What metrics best capture strategy decay in backtesting environments?",
            "How can we automate the detection of look-ahead bias in replay runs?"
        ]
    },
    "market_open_behavior": {
        "title": "Market Open Behavior",
        "summary": "Microstructure dynamics (extreme volatility, quote widening, volume surges) observed immediately after a new contract is listed.",
        "why_it_matters": "Enables capture of early mispricings before the market settles into a stable consensus range.",
        "formula": "Spread widening ratio: $$S_{ratio} = \\frac{Spread_{open}}{Spread_{typical}}$$",
        "open_questions": [
            "What is the typical time frame for a prediction contract to reach fair value after listing?",
            "How does listing hour affect the liquidity profile of the opening auction?"
        ]
    },
    "preload_timing": {
        "title": "Preload Timing",
        "summary": "The initialization period required by a trading algorithm to process historical order book state before executing active decisions.",
        "why_it_matters": "Incorrect preload windows cause algorithms to execute on incomplete state representations (e.g., stale moving averages).",
        "formula": "$$T_{preload} \\ge K \\cdot \\tau$$ where $\\tau$ is the historical window size and $K$ is a safety multiplier.",
        "open_questions": [
            "How do we optimize memory footprint during massive multi-day preloading cycles?",
            "What is the minimum historical data depth required for robust regime classification?"
        ]
    },

    # 04_PREDICTION_MARKETS
    "resolver_risk": {
        "title": "Resolver Risk",
        "summary": "The probability that the designated source of truth for a prediction contract resolves it incorrectly, ambiguously, or late.",
        "why_it_matters": "Can lead to total capital loss on positions that were correct according to reality, but incorrect to the resolver.",
        "formula": "$$P(Resolver\\_Failure) = P(Dispute) \\cdot P(Incorrect\\_Resolution | Dispute)$$",
        "open_questions": [
            "How can resolver risk be priced dynamically using historical dispute records?",
            "What premium is required to offset the risk of centralized resolver delays?"
        ]
    },
    "probability_drift": {
        "title": "Probability Drift",
        "summary": "The slow, structural movement of implied contract probabilities driven by continuous information flows.",
        "why_it_matters": "Must be distinguished from high-frequency noise and jump processes to manage inventory bounds effectively.",
        "formula": "Stochastic model: $$dp_t = \\mu(t, p_t) dt + \\sigma(t, p_t) dW_t$$ where $p_t$ is the contract implied probability.",
        "open_questions": [
            "What are the microstructural indicators that probability drift is accelerating?",
            "How do we model drift boundaries as contract probabilities approach 0 or 1?"
        ]
    },
    "near_resolution": {
        "title": "Near Resolution",
        "summary": "The final stage of a prediction contract where the price approaches either 0 or 1, and liquidity profiles change drastically.",
        "why_it_matters": "Spreads widen and order books thin, creating high execution risk but potential arbitrage opportunities.",
        "formula": "Time-to-expiration $T_{exp} \\to 0$, causing delta parameters to become extremely sensitive.",
        "open_questions": [
            "How does bid-ask spread behavior near resolution differ from typical intraday behavior?",
            "What is the optimal inventory limit when within 1 hour of contract settlement?"
        ]
    },
    "prediction_market_liquidity": {
        "title": "Prediction Market Liquidity",
        "summary": "The capacity of a prediction venue to absorb large order volumes with minimal price slippage.",
        "why_it_matters": "Directly bounds the size of position entry/exit and limits the efficacy of market maker operations.",
        "formula": "Liquidity metric: $$L_t = \\frac{Volume_{traded}}{\\Delta P}$$ over a specified observation window.",
        "open_questions": [
            "How does prediction market liquidity scale relative to open interest?",
            "What factors drive sudden liquidity drops in decentralized order books?"
        ]
    },
    "resolver_delay": {
        "title": "Resolver Delay",
        "summary": "The time gap between the occurrence of the contract's target event and the official resolution event on-chain.",
        "why_it_matters": "Ties up capital and increases exposure to secondary market volatility or dispute processes.",
        "formula": "$$\\Delta t_{resolution} = T_{resolved} - T_{event}$$",
        "open_questions": [
            "Does resolver delay correlate with contract category (e.g., weather vs politics)?",
            "What is the opportunity cost of capital locked during a disputed resolution?"
        ]
    },

    # 05_CROSS_VENUE
    "kalshi_vs_polymarket": {
        "title": "Kalshi vs Polymarket Dynamics",
        "summary": "Comparative study of price, speed, and volume differences between CFTC-regulated (Kalshi) and decentralized (Polymarket) venues.",
        "why_it_matters": "Identifies systematic pricing lags, regulatory premiums, and cross-venue arbitrage spreads.",
        "formula": "$$Spread_t = P^{Polymarket}_t - P^{Kalshi}_t$$ (adjusted for contract scale and settlement differences).",
        "open_questions": [
            "Which venue acts as the price discovery leader for major geopolitical events?",
            "How do KYC rules on Kalshi affect its liquidity relative to Polymarket?"
        ]
    },
    "relative_value": {
        "title": "Relative Value Trading",
        "summary": "A strategy targeting pricing discrepancies between highly correlated or identical contracts across different venues.",
        "why_it_matters": "Generates low-risk market-neutral profits by exploiting venue-specific order flows.",
        "formula": "$$RV\\_Spread_t = \\beta \\cdot P^A_t - P^B_t$$ where $\\beta$ is the hedge ratio.",
        "open_questions": [
            "What is the impact of transaction fees on cross-venue relative value spreads?",
            "How do we model execution risk when placing trades on two distinct blockchains/venues simultaneously?"
        ]
    },
    "cointegration": {
        "title": "Cointegration",
        "summary": "A statistical property where two or more non-stationary price series share a common stochastic trend, implying a stationary linear combination.",
        "why_it_matters": "Allows for the construction of mean-reverting spreads that are highly suitable for statistical arbitrage.",
        "formula": "If $P^A_t$ and $P^B_t$ are $I(1)$ series, there exists a vector $\\beta$ such that: $$y_t = P^A_t - \\beta P^B_t$$ is $I(0)$ (stationary).",
        "open_questions": [
            "How frequently do cointegration vectors break down during market stress events?",
            "What is the optimal estimation window for cointegration tests on hourly prediction data?"
        ]
    },
    "ou_mean_reversion": {
        "title": "Ornstein-Uhlenbeck (OU) Mean Reversion",
        "summary": "A stochastic process describing price spread movements that revert back to a long-term average value over time.",
        "why_it_matters": "Forms the mathematical basis for optimal entry, exit, and stop-loss boundaries in spread trading.",
        "formula": "Stochastic Differential Equation: $$dx_t = \\theta (\\mu - x_t) dt + \\sigma dW_t$$ where $\\theta$ is rate of reversion and $\\mu$ is long-term mean.",
        "open_questions": [
            "How do we estimate the reversion rate $\\theta$ accurately when spread data is highly discrete?",
            "How does variable volatility $\\sigma(t)$ affect the optimal trade entry thresholds?"
        ]
    },

    # 06_WEATHER_MARKETS
    "noaa": {
        "title": "NOAA Data Integration",
        "summary": "Parsing and structuring climate data from the National Oceanic and Atmospheric Administration to feed weather prediction models.",
        "why_it_matters": "Acts as the definitive source of truth for pricing temperature, precipitation, and hurricane contracts.",
        "formula": "Daily Degree Days calculation: $$CDD = \\max(0, T_{mean} - 65)$$\n$$HDD = \\max(0, 65 - T_{mean})$$",
        "open_questions": [
            "What is the cleanest API mapping for NOAA station observations in sub-hourly frequencies?",
            "How do we construct robust fill-ins for missing station readings?"
        ]
    },
    "source_lag": {
        "title": "Source Lag",
        "summary": "The time delay between local weather events occurring and the official registry of that data on NOAA/resolver pages.",
        "why_it_matters": "Creates temporary information gaps where trades can be executed on faster private data feeds.",
        "formula": "$$Lag = T_{publish} - T_{observation}$$",
        "open_questions": [
            "Which weather stations exhibit the longest transmission lags?",
            "How does source lag scale during extreme weather events?"
        ]
    },
    "forecast_disagreement": {
        "title": "Forecast Disagreement",
        "summary": "The variance or standard deviation between different meteorological model outputs (e.g., GFS vs ECMWF).",
        "why_it_matters": "Serves as a proxy for market uncertainty; higher disagreement implies higher option-implied volatility in weather contracts.",
        "formula": "$$Disagreement_t = StDev\\left(F^{GFS}_t, F^{ECMWF}_t, F^{UKMET}_t\\right)$$",
        "open_questions": [
            "How does forecast disagreement relate to contract spread width?",
            "Does disagreement decay monotonically as the contract target date approaches?"
        ]
    },
    "station_timing": {
        "title": "Station Timing",
        "summary": "The precise hourly schedule on which specific weather stations release observations.",
        "why_it_matters": "Enables synchronization of trading actions with the exact moments of news updates, minimizing latency exposure.",
        "formula": "$$Next\\_Update = t_{last\\_update} + \\Delta t_{period}$$",
        "open_questions": [
            "Are station timing tables static, or do they shift based on daylight savings or server load?",
            "How do we handle unannounced station reporting outages?"
        ]
    },
    "weather_fair_value": {
        "title": "Weather Fair Value Pricing",
        "summary": "Deriving the expected payoff of a weather contract by simulating temperature/precipitation paths using climatological history.",
        "why_it_matters": "Provides a baseline price curve to identify mispricings in highly illiquid weather derivative markets.",
        "formula": "Expected contract payoff: $$FV_{weather} = E\\left[\\text{Payoff}\\left(CDD_T\\right)\\right] = \\int P(CDD_T) \\cdot \\text{Payoff}(CDD_T) dCDD_T$$",
        "open_questions": [
            "What is the best way to account for climate change trends in historical weather baseline models?",
            "How should spatial correlation between stations be modeled to hedge regional weather risk?"
        ]
    },

    # 07_EXECUTION
    "execution_latency": {
        "title": "Execution Latency",
        "summary": "The complete round-trip time elapsed from a trading strategy issuing an order to receiving the matching engine's confirmation.",
        "why_it_matters": "High latency leads to queue priority loss, higher slippage, and increased cancellation failures.",
        "formula": "$$\\Lambda_{RTT} = \\Delta t_{network} + \\Delta t_{serialization} + \\Delta t_{matching}$$",
        "open_questions": [
            "How do gas pricing dynamics on Layer 2 blockchains impact execution latency?",
            "What is the optimal routing pathway to minimize network jitter to Polymarket CLOB servers?"
        ]
    },
    "partial_fill_risk": {
        "title": "Partial Fill Risk",
        "summary": "The risk that a large limit order is only partially filled, leaving the strategy with unhedged inventory exposure.",
        "why_it_matters": "Exposes the portfolio to directional market risk when the offsetting trade cannot be executed at the desired price.",
        "formula": "$$Unhedged\\_Exposure = Q_{target} - Q_{filled}$$",
        "open_questions": [
            "What are the typical partial fill rates for market makers in non-major contracts?",
            "How do we optimize partial fill mitigation policies in fast-moving markets?"
        ]
    },

    # 08_FAIR_VALUE
    "fair_value": {
        "title": "Fair Value Estimation",
        "summary": "The calculated equilibrium price of an asset, stripping away temporary local liquidity imbalances.",
        "why_it_matters": "Forms the baseline reference price for identifying profitable trading opportunities and managing spreads.",
        "formula": "$$FV_t = P_{mid, t} + f(Imbalance_t)$$ where $f$ is a calibrated adjustment function.",
        "open_questions": [
            "Should fair value be modeled as a discrete state or a continuous probability density?",
            "How do we scale fair value updates when transaction volume is extremely low?"
        ]
    },
    "dynamic_fair_value_curve": {
        "title": "Dynamic Fair Value Curve",
        "summary": "A parameterized curve adjusting the fair value estimate over time as the contract expiration date nears.",
        "why_it_matters": "Captures the accelerating rate of informational convergence in binary contracts as $T \\to 0$.",
        "formula": "$$FV(t) = P_{base}(t) + g(t) \\cdot (P_{event}(t) - P_{base}(t))$$ where $g(t) \\to 1$ as $t \\to T$.",
        "open_questions": [
            "How do event-driven information shocks affect the curve parameterization?",
            "What models best represent the non-linear decay of time value in binary contracts?"
        ]
    },
    "cross_venue_fair_value": {
        "title": "Cross Venue Fair Value",
        "summary": "An aggregated fair value estimate that integrates real-time price and volume data from multiple trading venues.",
        "why_it_matters": "Prevents local order book manipulation from throwing off pricing models, providing a more robust global signal.",
        "formula": "$$FV_{global} = \\sum_{i=1}^M w_i \\cdot FV_i$$ where $w_i \\propto \\frac{Volume_i}{Spread_i}$.",
        "open_questions": [
            "How do we handle asynchronous updates from venues with different latency profiles?",
            "What are the weights assigned to centralized vs decentralized prediction venues?"
        ]
    },

    # 09_REGIME_MODELS
    "volatility_regime": {
        "title": "Volatility Regime Classification",
        "summary": "Identifying the current state of market variance (low, normal, high) to adjust market making spreads and risk limits.",
        "why_it_matters": "Using the wrong spread size during high-volatility regimes leads to rapid inventory depletion and severe losses.",
        "formula": "Regime state $S_t \\in \\{Low, Normal, High\\}$ estimated via Markov Switching GARCH models.",
        "open_questions": [
            "What is the optimal lookback window for classifying volatility states in prediction markets?",
            "Does prediction market volatility scale differently than equity volatility under macro shocks?"
        ]
    },
    "trend_regime": {
        "title": "Trend Regime Identification",
        "summary": "Detecting whether price movements are predominantly driven by a directional drift (trending) or oscillating within a range (mean-reverting).",
        "why_it_matters": "Determines whether the algorithm should run momentum-following or mean-reverting market making sub-strategies.",
        "formula": "Trend strength: measured using indicators like ADX, Hurst Exponent ($H > 0.5$ trending, $H < 0.5$ mean-reverting), or Kalman filters.",
        "open_questions": [
            "How do we prevent false trend breakouts during low-liquidity hours?",
            "Can the Hurst exponent be calculated reliably on tick data with irregular intervals?"
        ]
    },
    "liquidity_regime": {
        "title": "Liquidity Regime Classification",
        "summary": "Categorizing the depth and resiliency of the limit order book into liquid, normal, or illiquid states.",
        "why_it_matters": "Triggers changes in execution strategies (e.g., switching from passive limit placement to aggressive execution).",
        "formula": "Liquidity indicator based on average bid-ask spread and volume depth: $$LR_t = g(Spread_t, Depth_t)$$.",
        "open_questions": [
            "What is the correlation between liquidity regimes and volatility regimes in prediction markets?",
            "How do gas price surges affect the transition probability of liquidity regimes?"
        ]
    },
    "session_intelligence": {
        "title": "Session Intelligence",
        "summary": "Analyzing intraday trading patterns and volume seasonalities based on time-of-day, geographic sessions, and weekly cycles.",
        "why_it_matters": "Adjusts liquidity provisioning to match historical active trading hours, reducing exposure during quiet, low-liquidity zones.",
        "formula": "Hourly volume seasonality index: $$S_h = \\frac{Volume_h}{Volume_{avg}}$$ where $h \\in [0, 23]$.",
        "open_questions": [
            "Are prediction market volume distributions primarily correlated with US Eastern Time or UTC?",
            "How does weekend trading volume behave compared to weekday sessions in political contracts?"
        ]
    },
    "market_personality": {
        "title": "Market Personality",
        "summary": "The behavioral profile of a prediction contract, characterized by participant behavior, news sensitivity, and consensus formation rates.",
        "why_it_matters": "Allows strategies to tailor risk parameters to specific market sectors (e.g., highly speculative pop culture vs systematic weather).",
        "formula": "Quantitative clustering of contracts based on volatility profiles, trade sizes, and resolution speeds.",
        "open_questions": [
            "How do we classify the 'personality' of a newly launched prediction market without historical data?",
            "Do celebrity prediction markets exhibit higher herd behavior than political markets?"
        ]
    },

    # 11_FORMULAS
    "obi": {
        "title": "Order Book Imbalance (Formula)",
        "summary": "Mathematical definition and calibration details of the Order Book Imbalance metric.",
        "why_it_matters": "Provides a clean, standardized formula for high-frequency order book tracking.",
        "formula": "$$OBI = \\frac{Q_b - Q_a}{Q_b + Q_a}$$ where $Q_b$ is the quantity at the best bid and $Q_a$ is the quantity at the best ask.",
        "open_questions": [
            "Should the formula include the next 3 levels of order book depth with decay weights?",
            "How does OBI behave when tick sizes are extremely large relative to asset value?"
        ]
    },
    "microprice": {
        "title": "Microprice (Formula)",
        "summary": "Mathematical definition and weighting structures for calculating the microprice of an order book.",
        "why_it_matters": "Standardizes the mid-price adjustments used across all pricing models.",
        "formula": "$$P_{micro} = \\frac{Q_b P_a + Q_a P_b}{Q_b + Q_a}$$ where $P_b, P_a$ are best bid and ask prices, and $Q_b, Q_a$ are their respective quantities.",
        "open_questions": [
            "Is the microprice an unbiased estimator of transaction prices in the next 100 milliseconds?",
            "What is the mathematical relation between OBI and microprice?"
        ]
    },
    "hawkes_process": {
        "title": "Hawkes Process (Formula)",
        "summary": "Mathematical model of self-exciting point processes used to model clustered order flow.",
        "why_it_matters": "Replaces traditional memoryless Poisson arrival models with memory-aware arrival distributions.",
        "formula": "Conditional intensity: $$\\lambda(t) = \\mu(t) + \\sum_{t_i < t} \\alpha e^{-\\beta (t - t_i)}$$ where $\\mu$ is baseline intensity, $\\alpha$ is impact factor, and $\\beta$ is decay rate.",
        "open_questions": [
            "What numerical methods offer the fastest parameter calibration on large tick logs?",
            "How do we model multi-dimensional Hawkes processes to represent bid and ask interactions?"
        ]
    }
}

# Add matching keys for remaining formulas in 11_FORMULAS
FOR_FORMULA = ["avellaneda_stoikov", "glft", "ou_mean_reversion", "cointegration", "reservation_price", "inventory_skew"]
for k in FOR_FORMULA:
    if k in CONCEPTS_DATA:
        # Create a matching formula note mapping
        CONCEPTS_DATA[k + "_formula"] = {
            "title": f"{CONCEPTS_DATA[k]['title']} (Formula)",
            "summary": f"Mathematical formulation of the {CONCEPTS_DATA[k]['title']} model.",
            "why_it_matters": CONCEPTS_DATA[k]["why_it_matters"],
            "formula": CONCEPTS_DATA[k]["formula"],
            "open_questions": CONCEPTS_DATA[k]["open_questions"]
        }


def make_note_content(concept_id: str, data: dict) -> str:
    """Generate structured markdown note content matching the template."""
    title = data["title"]
    summary = data["summary"]
    why_it_matters = data["why_it_matters"]
    formula = data["formula"]
    open_questions_lines = "\n".join([f"- {q}" for q in data["open_questions"]])

    # Generate Related Frontiers section links
    matching_frontiers = FRONTIERS_ENTITIES_MAP.get(concept_id.replace("_formula", ""), [])
    frontiers_section = ""
    for item in matching_frontiers:
        frontiers_section += f"- [[{item}]]\n"
    for item in SYNTHESIS_LINKS:
        frontiers_section += f"- [[{item}]]\n"

    content = f"""# {title}

## Summary
{summary}

## Why It Matters
{why_it_matters}

## Formula / Model
{formula}

## Linked Concepts
[[Replay]]
[[Inventory]]
[[Lifecycle]]

## Related Frontiers
{frontiers_section}
## Open Questions
{open_questions_lines}

Governance:
- truth_status: unverified
- confidence: educational
- operator_review: required
"""
    return content


def setup_directories() -> None:
    """Create directory structure for 55_QUANT_LEARNING_OS and outputs."""
    QUANT_LEARNING_DIR.mkdir(parents=True, exist_ok=True)
    for mod_dir, _ in MODULES:
        (QUANT_LEARNING_DIR / mod_dir).mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Created directories under {QUANT_LEARNING_DIR} and {OUTPUT_DIR}")


def seed_notes() -> list[dict]:
    """Write all seed curriculum markdown files and return note details."""
    notes_info = []

    # Map folders to concept lists
    folder_concepts = {
        "01_MARKET_MICROSTRUCTURE": ["order_book_imbalance", "micro_price", "queue_priority", "fill_quality", "order_flow_toxicity", "market_impact"],
        "02_INVENTORY_MODELS": ["avellaneda_stoikov", "glft", "reservation_price", "inventory_skew", "inventory_risk", "hawkes_inventory"],
        "03_REPLAY_INTELLIGENCE": ["replay_starvation", "continuity_drift", "lifecycle_timing", "replay_continuity", "replay_analytics", "market_open_behavior", "preload_timing"],
        "04_PREDICTION_MARKETS": ["resolver_risk", "probability_drift", "near_resolution", "prediction_market_liquidity", "resolver_delay"],
        "05_CROSS_VENUE": ["kalshi_vs_polymarket", "relative_value", "cointegration", "ou_mean_reversion"],
        "06_WEATHER_MARKETS": ["noaa", "source_lag", "forecast_disagreement", "station_timing", "weather_fair_value"],
        "07_EXECUTION": ["fill_quality", "queue_priority", "execution_latency", "partial_fill_risk"],
        "08_FAIR_VALUE": ["fair_value", "dynamic_fair_value_curve", "cross_venue_fair_value"],
        "09_REGIME_MODELS": ["volatility_regime", "trend_regime", "liquidity_regime", "session_intelligence", "market_personality"],
        "11_FORMULAS": ["avellaneda_stoikov_formula", "glft_formula", "ou_mean_reversion_formula", "cointegration_formula", "microprice", "obi", "reservation_price_formula", "inventory_skew_formula", "hawkes_process"],
    }

    for folder, concepts in folder_concepts.items():
        for concept_id in concepts:
            # Determine correct filename
            filename_id = concept_id.replace("_formula", "")
            file_name = f"{filename_id}.md"
            file_path = QUANT_LEARNING_DIR / folder / file_name

            # Lookup template data
            data = CONCEPTS_DATA.get(concept_id)
            if not data:
                # Fallback if missing
                data = {
                    "title": concept_id.replace("_", " ").title(),
                    "summary": f"Core concept note for {concept_id.replace('_', ' ')}.",
                    "why_it_matters": "Essential component of prediction market lifecycle tracking.",
                    "formula": "TBD",
                    "open_questions": ["What is the initial validation pathway?"]
                }

            note_content = make_note_content(concept_id, data)
            file_path.write_text(note_content, encoding="utf-8")

            # Collect note details for registry
            notes_info.append({
                "concept_id": concept_id,
                "name": data["title"],
                "module": folder,
                "file_name": file_name,
                "file_path": f"obsidian_quant_research_os/55_QUANT_LEARNING_OS/{folder}/{file_name}",
                "linked_concepts": CORE_LINKS,
                "related_frontiers": FRONTIERS_ENTITIES_MAP.get(filename_id, [])
            })

    print(f"Seeded {len(notes_info)} concept notes successfully.")
    return notes_info


def generate_json_outputs(notes: list[dict]) -> None:
    """Generate index, registry, and graph JSON files."""
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    safety = {
        "runtime_behavior_changed": False,
        "trading_runtime_modified": False,
        "replay_logic_modified": False,
        "runtime_repo_modified": False,
        "protected_runtime_repo_scanned": False,
        "secrets_exposed": False,
        "files_deleted": False,
        "truth_promoted": False,
    }

    # 1. quant_curriculum_index.json
    modules_map = {m_id: {"id": m_id, "name": m_name, "concepts": []} for m_id, m_name in MODULES}
    for note in notes:
        m_id = note["module"]
        if m_id in modules_map:
            modules_map[m_id]["concepts"].append({
                "name": note["name"],
                "file_name": note["file_name"],
                "path": note["file_path"]
            })

    curriculum_index = {
        "generated_at": now_iso,
        "modules": [modules_map[m_id] for m_id, _ in MODULES],
        "safety": safety
    }
    (OUTPUT_DIR / "quant_curriculum_index.json").write_text(
        json.dumps(curriculum_index, indent=2, sort_keys=True), encoding="utf-8"
    )

    # 2. quant_topic_registry.json
    topics = {}
    for note in notes:
        topics[note["concept_id"]] = {
            "name": note["name"],
            "module": note["module"],
            "file_path": note["file_path"],
            "linked_concepts": note["linked_concepts"],
            "related_frontiers": note["related_frontiers"],
            "governance": {
                "truth_status": "unverified",
                "confidence": "educational",
                "operator_review": "required"
            }
        }

    topic_registry = {
        "generated_at": now_iso,
        "topics": topics,
        "safety": safety
    }
    (OUTPUT_DIR / "quant_topic_registry.json").write_text(
        json.dumps(topic_registry, indent=2, sort_keys=True), encoding="utf-8"
    )

    # 3. quant_learning_graph.json
    nodes = []
    edges = []
    seen_nodes = set()

    # Add core concept nodes
    for core in CORE_LINKS:
        nodes.append({"id": core, "label": core, "type": "concept_root"})
        seen_nodes.add(core)

    # Add module nodes
    for m_id, m_name in MODULES:
        nodes.append({"id": m_id, "label": m_name, "type": "module"})
        seen_nodes.add(m_id)

    for note in notes:
        concept_id = note["concept_id"]
        # Concept node
        if concept_id not in seen_nodes:
            nodes.append({"id": concept_id, "label": note["name"], "type": "concept"})
            seen_nodes.add(concept_id)

        # Edge from module to concept
        edges.append({
            "source": note["module"],
            "target": concept_id,
            "type": "contains"
        })

        # Edges to core links
        for core in CORE_LINKS:
            edges.append({
                "source": concept_id,
                "target": core,
                "type": "links_to"
            })

        # Edges to related frontiers/entities
        for frontier in note["related_frontiers"]:
            if frontier not in seen_nodes:
                nodes.append({"id": frontier, "label": frontier.replace("ENTITY_", "").replace("FRONTIER_", "").replace("_", " ").title(), "type": "frontier" if "FRONTIER_" in frontier else "entity"})
                seen_nodes.add(frontier)
            edges.append({
                "source": concept_id,
                "target": frontier,
                "type": "relates_to"
            })

    learning_graph = {
        "generated_at": now_iso,
        "nodes": nodes,
        "edges": edges,
        "safety": safety
    }
    (OUTPUT_DIR / "quant_learning_graph.json").write_text(
        json.dumps(learning_graph, indent=2, sort_keys=True), encoding="utf-8"
    )

    print(f"Generated curriculum index, topic registry, and learning graph JSON outputs.")


def update_master_index() -> None:
    """Register the new 55_QUANT_LEARNING_OS module folder in MASTER_QUANT_OS_INDEX.md."""
    if not MASTER_INDEX_FILE.exists():
        print(f"Warning: Master index file not found at {MASTER_INDEX_FILE}")
        return

    content = MASTER_INDEX_FILE.read_text(encoding="utf-8")

    # Insert into Vault Map
    vault_map_pattern = r"(- `50_EXTERNAL_RESEARCH` - .*?\n)"
    match = re.search(vault_map_pattern, content)
    if match:
        target_line = match.group(1)
        insertion = "- `55_QUANT_LEARNING_OS` - curated quantitative learning curriculum, formulas, papers, and frontiers.\n"
        if "55_QUANT_LEARNING_OS" not in content:
            content = content.replace(target_line, target_line + insertion)
            print("Registered 55_QUANT_LEARNING_OS in Vault Map.")

    # Insert into Active Notes
    active_section_pattern = r"(## Active Notes \(Phase 29 - 2026-05-19\)\n(?:.*?\n)+?)(?=\n---|\n## Next Action)"
    match_active = re.search(active_section_pattern, content)
    if match_active:
        target_block = match_active.group(1)
        new_phase_block = """
## Active Notes (Phase 55 — 2026-05-23)

### `55_QUANT_LEARNING_OS`
- [[01_MARKET_MICROSTRUCTURE/order_book_imbalance|Order Book Imbalance]] — volume asymmetry price signals
- [[02_INVENTORY_MODELS/avellaneda_stoikov|Avellaneda Stoikov]] — optimal market making with inventory skew
- [[03_REPLAY_INTELLIGENCE/replay_starvation|Replay Starvation]] — replay queue starvation and backtesting drift
- [[04_PREDICTION_MARKETS/resolver_risk|Resolver Risk]] — resolution timing lag and dispute probabilities
- [[11_FORMULAS/obi|Order Book Imbalance (Formula)]] — mathematical formulations of OBI, microprice, and Hawkes processes
"""
        if "Phase 55" not in content:
            content = content.replace(target_block, target_block + new_phase_block)
            print("Registered Phase 55 active notes in master index.")

    MASTER_INDEX_FILE.write_text(content, encoding="utf-8")


def run_graph_build() -> None:
    """Run hermes_graph_intelligence build to update obsidian index."""
    try:
        import hermes_graph_intelligence
        print("Starting Graph Intelligence rebuild...")
        result = hermes_graph_intelligence.build_graph_intelligence()
        print(f"Graph Intelligence rebuild complete! Density: {result.get('graph_density', 0):.1%}")
    except Exception as e:
        print(f"Error rebuilding graph intelligence: {e}")


def main() -> None:
    setup_directories()
    notes = seed_notes()
    generate_json_outputs(notes)
    update_master_index()
    run_graph_build()
    print("Quant Learning OS build successfully finalized!")


if __name__ == "__main__":
    main()
