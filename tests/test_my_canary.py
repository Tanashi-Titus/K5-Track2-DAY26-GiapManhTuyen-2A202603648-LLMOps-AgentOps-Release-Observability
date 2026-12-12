from lab.canary import StickyRouter


def test_existing_session_keeps_cohort_when_canary_percentage_changes():
    router = StickyRouter(salt="test")
    router.set_percent(20)
    session_id = "existing-ticket"
    first = router.assign(session_id)

    router.set_percent(100 if first == "stable" else 0)
    assert router.assign(session_id) == first


def test_abort_sends_new_sessions_to_stable_and_returns_sorted_canary_sessions():
    router = StickyRouter(salt="test")
    router.set_percent(100)
    router.assign("z-ticket")
    router.assign("a-ticket")

    assert router.abort() == ["a-ticket", "z-ticket"]
    assert router.assign("new-ticket") == "stable"
    assert router.assign("z-ticket") == "canary"
