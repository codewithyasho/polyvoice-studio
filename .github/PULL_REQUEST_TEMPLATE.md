## Summary
<!-- Describe what this PR changes and why -->

## Type of Change
- [ ] Bug fix
- [ ] New TTS/STT/audio feature
- [ ] UI / UX improvement
- [ ] Security / CI / Docker improvement
- [ ] Documentation

## Verification Checklist
- [ ] `npx tsc --noEmit && npm run build` passes in `studio/frontend`
- [ ] `pytest studio/backend/tests/test_security_api.py` passes
- [ ] Verified no API keys, `.env`, `studio/data/*`, or binary artifacts are included
