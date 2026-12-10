# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

React 18 + TypeScript + Vite for the frontend; Python 3.12 + FastAPI for the planned backend. This first prototype is visual-only and does not implement a backend or connect data providers.

## Users

An individual investor in Mexico who follows U.S. equities, thinks and tracks personal expenses in MXN, and wants evidence-based context when a holding falls in price.

## Product Purpose

Singular is intended to help the user inspect a company's valuation history and business health separately, understand the assumptions behind derived figures, and revisit the conditions behind an investment thesis. Success means making evidence, missing data, and uncertainty legible without presenting an estimate as certainty.

## Positioning

The product combines historical valuation context, business-health checks, and a decision journal so a price decline can be evaluated against explicit business evidence rather than price movement alone.

## Operating Context

The intended workflow is local-first analysis of U.S. stocks for an individual investor based in Mexico. Company and market data may require external providers; private portfolio and journal information should remain local and must not be sent to data vendors. This initial demo uses synthetic data only.

## Capabilities and Constraints

The supplied specification defines planned areas including a watchlist/dashboard, company detail, valuation scenarios, business health, analog episodes, accounting flags, portfolio, journal, alerts, macro context, and backtesting. These are product goals, not implemented or validated capabilities. This prototype is visual-only: no financial calculations, data ingestion, backend, persistence, authentication, or external requests. Synthetic examples must be visibly labeled and must not be confused with real market data. Analyst estimates and survival-bias-aware historical universes may require an additional data source; no paid source is assumed.

## Evidence on Hand

The user supplied a detailed product and technical specification in the conversation. No real market dataset, verified financial analysis, customer evidence, or provider credentials are included. All values in the first demo are fictitious.

## Product Principles

- Separate price behavior from business condition.
- Make assumptions, sources, dates, and missing data visible in the eventual product.
- Represent future valuation as ranges and scenarios, not an unsupported single target.
- Do not use later-published information in historical analysis.
- Keep private portfolio and journal data local.
- Do not imply that historical outcomes guarantee future results.

## Accessibility & Inclusion

The planned interface should be responsive, keyboard accessible, and not rely on color alone to convey financial or health states. Spanish (Mexico) is the interface language.
