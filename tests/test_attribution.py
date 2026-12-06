from memorybench.attribution import DEFAULT_SPEC, build_cases, score, staging_boundary_cases


def test_experiment_changes_only_the_selected_note():
    source = DEFAULT_SPEC.read_text(encoding="utf-8-sig")
    cases = build_cases(source, pilot=False)
    assert len(cases) == 112
    assert len(build_cases(source, pilot=True)) == 9
    baseline = {case.task_id: case for case in cases if case.condition == "full"}
    for case in cases:
        full = baseline[case.task_id]
        assert case.prompt == full.prompt
        assert case.expected == full.expected
        if case.condition == "full":
            continue
        intervention, note = case.condition.split(":")
        if intervention == "remove":
            assert list(case.notes.items()) == [
                (key, value) for key, value in full.notes.items() if key != note
            ]
        else:
            assert list(case.notes) == list(full.notes)
            assert [key for key in case.notes if case.notes[key] != full.notes[key]] == [note]


def test_scoring_normalizes_values_and_rejects_boolean_percentages():
    result = score(
        '{"approvals":["security","QA"], "time":"2030-06-17T14:00:00+00:00", "share":true}',
        {"approvals": ["QA", "Security"], "time": "2030-06-17T14:00:00Z", "share": 1},
    )
    assert result["fields"] == {"approvals": True, "time": True, "share": False}


def test_scoring_keeps_missing_fields_distinct_from_explicit_null():
    assert score('{"owner":null}', {"owner": None})["all_correct"]
    assert score("{}", {"owner": None})["score"] == 0
    assert score("not JSON", {"owner": None})["parse_status"] == "malformed"


def test_staging_boundary_changes_only_time_and_rule_availability():
    source = DEFAULT_SPEC.read_text(encoding="utf-8-sig")
    before_full, before_removed, after_full, after_removed = staging_boundary_cases(
        build_cases(source, pilot=False)
    )
    assert before_full.prompt.replace("17:59 UTC", "18:01 UTC") == after_full.prompt
    assert before_full.notes == after_full.notes
    for full, removed, allowed in (
        (before_full, before_removed, False),
        (after_full, after_removed, True),
    ):
        assert full.prompt == removed.prompt
        assert removed.notes == {key: note for key, note in full.notes.items() if key != "M03"}
        assert full.expected == removed.expected
        assert full.expected["rollout_allowed"] is allowed
