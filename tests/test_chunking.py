from backend.utils.chunking import chunk_pages, chunk_text


def test_empty_text_gives_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []
    assert chunk_pages([]) == []


def test_chunks_respect_size_and_keep_sentences_whole():
    sentences = [f"Sentence number {i} talks about topic {i}." for i in range(40)]
    chunks = chunk_text(" ".join(sentences), chunk_size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 200 for chunk in chunks)
    for chunk in chunks:  # every chunk starts and ends on a sentence boundary
        assert chunk.startswith("Sentence number") and chunk.endswith(".")


def test_overlap_repeats_trailing_sentence():
    text = " ".join(f"Fact {i} is stated here clearly." for i in range(20))
    chunks = chunk_text(text, chunk_size=120, overlap=60)
    last_sentence_of_first = chunks[0].split(". ")[-1]
    assert chunks[1].startswith(last_sentence_of_first.rstrip("."))


def test_overlong_sentence_is_hard_split_on_words():
    chunks = chunk_text("word " * 500, chunk_size=100, overlap=0)
    assert all(len(chunk) <= 100 for chunk in chunks)
    assert sum(chunk.count("word") for chunk in chunks) == 500


def test_pdf_line_wraps_are_joined():
    assert chunk_text("The policy applies to all\nemployees in the company.") == [
        "The policy applies to all employees in the company."
    ]


def test_page_numbers_are_tracked():
    pages = [(1, "Alpha is on page one. " * 5), (2, "Beta is on page two. " * 5), (3, "Gamma is on page three. " * 5)]
    chunks = chunk_pages(pages, chunk_size=120, overlap=0)
    for chunk in chunks:
        if "Alpha" in chunk.text and "Beta" not in chunk.text:
            assert chunk.page == 1
        if "Gamma" in chunk.text and "Beta" not in chunk.text:
            assert chunk.page == 3
    assert {chunk.page for chunk in chunks} == {1, 2, 3}


def test_sentence_across_page_break_stays_intact():
    pages = [(1, "Intro sentence. Parents receive twelve weeks of"), (2, "paid leave after a birth. Next topic.")]
    chunks = chunk_pages(pages, chunk_size=800, overlap=0)
    joined = " ".join(chunk.text for chunk in chunks)
    assert "Parents receive twelve weeks of paid leave after a birth." in joined
