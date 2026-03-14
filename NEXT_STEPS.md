# Next steps

## Immediate improvements
- Replace mock dashboard data with authenticated backend fetch
- Add Alembic migrations
- Encrypt exchange API secrets properly
- Add Celery/Redis scheduled bot cycles
- Add real market data ingestion
- Add exchange adapters behind a common interface
- Add paper/live execution toggle with strong safeguards
- Add test suite

## Safe rollout path
1. Finish paper trading
2. Add paper performance analytics
3. Add staging environment
4. Add observability and alerts
5. Add legal review and risk disclosures
6. Only then consider live trading with opt-in permissions
