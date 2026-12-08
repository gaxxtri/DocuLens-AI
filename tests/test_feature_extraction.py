from zipfile import ZipFile

from PIL import Image

from modules.extraction.annotations import extract_annotations
from modules.extraction.bookmarks import extract_bookmarks
from modules.extraction.coordinates import extract_text_coordinates
from modules.extraction.graphics import extract_graphics
from modules.extraction.hyperlinks import extract_hyperlinks
from modules.extraction.images import extract_images, zip_extracted_images
from modules.extraction.metadata import extract_metadata
from modules.extraction.tables import extract_tables
from modules.extraction.text import extract_multiple_text, extract_text_pages


def test_text_pages_metadata_and_orientation(feature_pdf):
    pages = extract_text_pages(feature_pdf)
    assert len(pages) == 4
    assert "Normal paragraph: sample text" in pages[0]["text"]
    assert "Second page content" in pages[1]["text"]
    assert "Landscape page content" in pages[2]["text"]
    assert [page["page"] for page in pages] == [1, 2, 3, 4]
    metadata = extract_metadata(feature_pdf)
    assert metadata["title"] == "QA Feature Fixture"
    assert metadata["author"] == "PDF Platform QA"
    assert metadata["subject"] == "Automated extraction fixture"
    assert metadata["page_count"] == 4


def test_multiple_pdf_text_extraction(feature_pdf, invoice_pdf):
    results = extract_multiple_text([feature_pdf, invoice_pdf])
    assert set(results) == {"feature_fixture.pdf", "invoice_fixture.pdf"}
    assert "PDF Intelligence QA Fixture" in results["feature_fixture.pdf"][0]["text"]
    assert "INV-2048" in results["invoice_fixture.pdf"][0]["text"]


def test_embedded_images_are_openable_and_zip_downloadable(feature_pdf, tmp_path):
    images = extract_images(feature_pdf, tmp_path / "images")
    assert len(images) == 1
    assert images[0]["page"] == 4
    with Image.open(images[0]["path"]) as image:
        image.verify()
    archive_path = zip_extracted_images(images, tmp_path / "images.zip")
    with ZipFile(archive_path) as archive:
        assert len(archive.namelist()) == 1
        assert archive.testzip() is None


def test_tables_links_bookmarks_coordinates_graphics_annotations(feature_pdf):
    tables = extract_tables(feature_pdf)
    assert len(tables) == 1
    table = tables[0]["dataframe"]
    assert tables[0]["page"] == 1
    assert table.shape == (2, 3)
    assert table.iloc[0].tolist() == ["Notebook", "2", "5.00"]

    links = extract_hyperlinks(feature_pdf)
    assert "https://example.com/qa" in links["uri"].tolist()
    assert links.iloc[0]["page"] == 1
    internal_links = links[links["page_destination"].notna()]
    assert not internal_links.empty
    assert int(internal_links.iloc[0]["page_destination"]) == 1

    bookmarks = extract_bookmarks(feature_pdf)
    assert bookmarks[0]["title"] == "Fixture Start"
    assert bookmarks[0]["page"] == 1

    coordinates = extract_text_coordinates(feature_pdf)
    assert not coordinates.empty
    assert (coordinates["x1"] >= coordinates["x0"]).all()
    assert (coordinates["y1"] >= coordinates["y0"]).all()
    assert set(coordinates["page"]) >= {1, 2, 3}

    graphics = extract_graphics(feature_pdf)
    assert not graphics.empty
    assert graphics[["x0", "y0", "x1", "y1"]].notna().any(axis=None)
    assert {"line", "rectangle"} <= set(graphics["type"])

    annotations = extract_annotations(feature_pdf)
    assert {"Highlight", "Text"} <= set(annotations["type"])
    assert "Fixture highlight comment" in annotations["content"].tolist()
