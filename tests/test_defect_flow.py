"""Issue #28 - Defect yaşam döngüsü kuralları (birim testleri, Flask gerekmez)."""
import defect_flow as df


def test_every_status_has_transition_entry():
    assert set(df.DEFECT_TRANSITIONS) == set(df.DEFECT_STATUSES)
    for targets in df.DEFECT_TRANSITIONS.values():
        for target, role in targets:
            assert target in df.DEFECT_STATUSES and role in ("developer", "qa")


def test_developer_can_never_close_defect():
    for status in df.DEFECT_STATUSES:
        assert "Kapandı" not in df.allowed_defect_moves(status, "developer", True)


def test_only_qa_and_admin_can_close():
    assert df.allowed_defect_moves("Test Bekliyor", "qa", False) == ["Kapandı", "Tekrar Açıldı"]
    assert "Kapandı" in df.allowed_defect_moves("Test Bekliyor", "admin", False)
    assert df.allowed_defect_moves("Test Bekliyor", "ops", False) == []


def test_developer_moves_only_own_defect():
    assert df.allowed_defect_moves("Açık", "developer", True) == ["İnceleniyor"]
    assert df.allowed_defect_moves("Açık", "developer", False) == []


def test_closed_defect_has_no_moves():
    assert df.allowed_defect_moves("Kapandı", "admin", True) == []


def test_validation_rejects_empty_required_fields():
    errors = df.validate_defect_form({"title": " ", "description": "", "severity": "",
                                      "priority": ""})
    assert len(errors) == 4


def test_validation_rejects_unknown_values_and_accepts_valid():
    bad = {"title": "t", "description": "d", "severity": "Blocker", "priority": "Urgent"}
    assert len(df.validate_defect_form(bad)) == 2
    good = {"title": "t", "description": "d", "severity": "Major", "priority": "High"}
    assert df.validate_defect_form(good) == []


def test_validation_rejects_too_long_title():
    form = {"title": "x" * 201, "description": "d", "severity": "Minor", "priority": "Low"}
    assert any("en fazla" in e for e in df.validate_defect_form(form))
