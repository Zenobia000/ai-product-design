from app.pipeline.redact import is_valid_tw_id, redact


def test_rules():
    text = "我是王小明，手機 0912-345-678，身分證 A123456789，信箱 a.b@example.com，公司電話 (02)2345-6789"
    out, spans = redact(text, ["王小明"])
    for secret in ["王小明", "0912-345-678", "A123456789", "a.b@example.com", "2345-6789"]:
        assert secret not in out
    assert {s["type"] for s in spans} == {"姓名", "電話", "身分證", "Email"}


def test_given_name_only():
    out, _ = redact("小明你覺得呢", ["王小明"])
    assert "小明" not in out


def test_spoken_phone():
    out, _ = redact("我的電話是零九一二三四五六七八", [])
    assert "[電話]" in out


def test_no_false_positive_on_normal_numbers():
    out, spans = redact("我大概停留了 20 秒，買了 3 件", [])
    assert spans == []


def test_tw_id_checksum():
    assert is_valid_tw_id("A123456789")
    assert not is_valid_tw_id("A123456788")
