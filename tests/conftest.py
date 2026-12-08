from pathlib import Path
import pytest

from tests.fixtures.generate_fixtures import generate_fixtures


FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(scope="session", autouse=True)
def ensure_pdf_fixtures():
    generate_fixtures(FIXTURES)


@pytest.fixture
def feature_pdf():
    return FIXTURES / "feature_fixture.pdf"


@pytest.fixture
def complex_conversion_pdf():
    return FIXTURES / "complex_conversion_fixture.pdf"


@pytest.fixture
def invoice_pdf():
    return FIXTURES / "invoice_fixture.pdf"


@pytest.fixture
def invoice_variation_pdf():
    return FIXTURES / "invoice_variation_fixture.pdf"


@pytest.fixture
def invoice_unusual_pdf():
    return FIXTURES / "invoice_unusual_fixture.pdf"


@pytest.fixture
def invoice_scanned_pdf():
    return FIXTURES / "invoice_scanned_fixture.pdf"


@pytest.fixture
def receipt_pdf():
    return FIXTURES / "receipt_fixture.pdf"


@pytest.fixture
def receipt_variation_pdf():
    return FIXTURES / "receipt_variation_fixture.pdf"


@pytest.fixture
def receipt_scanned_pdf():
    return FIXTURES / "receipt_scanned_fixture.pdf"


@pytest.fixture
def form_pdf():
    return FIXTURES / "form_fixture.pdf"


@pytest.fixture
def scanned_pdf():
    return FIXTURES / "scanned_fixture.pdf"
