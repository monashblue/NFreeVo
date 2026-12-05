from qdapp.core.offsets import OffsetMap

def test_offsets_round_trip_with_emoji():
    text = "A🙂B🧑‍🎓C"
    offsets = OffsetMap(text)
    for cp in range(len(text)+1):
        assert offsets.from_qt(offsets.to_qt(cp)) == cp
