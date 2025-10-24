import os
import shutil
import pytest

from python_bootcamp_cloudorbit.chapter2.phone_book import (
    CONFIG_FILE_NAME,
    PhoneBook,
    KEY_DATABASE_TYPE,
    KEY_DATABASE_LOCATION,
)
from tests.chapter2.tud_test_base import set_keyboard_input, get_display_output

# define test paths
TEST_DIR = os.path.dirname(os.path.realpath(__file__))
CONFIG_FILE_PATH = os.path.abspath(
    os.path.join(
        TEST_DIR, "..", "..", "python_bootcamp_cloudorbit", "chapter2", CONFIG_FILE_NAME
    )
)
OUTPUT_DIR = os.path.join(TEST_DIR, "output")


@pytest.fixture(autouse=True)
def cleanup():
    """Remove config and output dirs before and after each test"""
    if os.path.exists(CONFIG_FILE_PATH):
        os.remove(CONFIG_FILE_PATH)
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)
    yield
    if os.path.exists(CONFIG_FILE_PATH):
        os.remove(CONFIG_FILE_PATH)
    if os.path.exists(OUTPUT_DIR):
        shutil.rmtree(OUTPUT_DIR)


def test_create_config_file_json():
    set_keyboard_input(["json", OUTPUT_DIR, "q"])
    PhoneBook()
    expected = f"[DEFAULT]\n{KEY_DATABASE_TYPE} = json\n{KEY_DATABASE_LOCATION} = {OUTPUT_DIR}\n\n"
    with open(CONFIG_FILE_PATH, "r") as fp:
        output = fp.read()
    assert expected == output


def test_create_config_file_xml():
    set_keyboard_input(["xml", OUTPUT_DIR, "q"])
    PhoneBook()
    expected = f"[DEFAULT]\n{KEY_DATABASE_TYPE} = xml\n{KEY_DATABASE_LOCATION} = {OUTPUT_DIR}\n\n"
    with open(CONFIG_FILE_PATH, "r") as fp:
        output = fp.read()
    assert expected == output


@pytest.mark.parametrize(
    "config, expected_file_contents",
    [
        (
            "xml",
            '<?xml version="1.0" ?>\n<root>\n    <contact>\n        <phonenumber>10</phonenumber>\n        <name>name1</name>\n    </contact>\n</root>\n',
        ),
        (
            "json",
            '{\n    "10": "name1"\n}',
        ),
    ],
)
def test_phone_book_operations(config, expected_file_contents):
    """Test adding, retrieving, and deleting contacts"""
    set_keyboard_input(
        [
            config,
            OUTPUT_DIR,
            "1",
            "10",
            "name1",
            "1",
            "100",
            "name2",
            "1",
            "1000",
            "name3",
            "2",
            "1000",
            "1",
            "1001",
            "name2",
            "3",
            "name2",
            "4",
            "1000",
            "5",
            "name2",
            "q",
        ]
    )

    expected_messages = [
        "Name found for 1000 is name3",
        "Phone numbers associated with name2 are ['100', '1001']",
        "Removed contact for 1000 is ('1000', 'name3')",
        "Removed contacts for name2 are [('100', 'name2'), ('1001', 'name2')]",
    ]

    PhoneBook()
    std_out = get_display_output()

    for msg in expected_messages:
        assert msg in std_out

    with open(os.path.join(OUTPUT_DIR, f"database.{config}"), "r") as fp:
        file_output = fp.read()
    assert expected_file_contents == file_output
