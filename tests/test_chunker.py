
from processing.chunker import clean_text, chunk_text


def test_clean_text_removes_null_characters():
    text = "Hello\x00 World"
    assert clean_text(text) == "Hello World"


def test_clean_text_normalizes_whitespace():
    text = "Hello    World\n\n\nPython"
    assert clean_text(text) == "Hello World\n\nPython"


def test_clean_text_removes_extra_spaces_at_edges():
    text = "   Hello World   "
    assert clean_text(text) == "Hello World"


def test_chunk_text_returns_empty_list_for_empty_text():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_splits_into_correct_chunks():
    text = " ".join(f"word{i}" for i in range(1000))

    chunks = chunk_text(text, chunk_size=500, overlap=80)

    assert len(chunks) == 3
    assert len(chunks[0].split()) == 500
    assert len(chunks[1].split()) == 500
    assert len(chunks[2].split()) == 160


def test_chunk_text_preserves_overlap():
    text = " ".join(f"word{i}" for i in range(600))

    chunks = chunk_text(text, chunk_size=500, overlap=80)

    first_words = chunks[0].split()
    second_words = chunks[1].split()

    assert first_words[-80:] == second_words[:80]
