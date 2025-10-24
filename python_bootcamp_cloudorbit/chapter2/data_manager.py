"""
data_manager.py

Author: Areeb Khan (modified)
Purpose:
 - Implements DataManager abstract class and concrete JsonDataManager and XmlDataManager
 - Improved with safe file I/O and exception handling
 - Preserves original behavior and file formats required by tests
"""

import json
import os
import xml.etree.ElementTree as ETree
from abc import ABC, abstractmethod
from xml.dom import minidom
import logging

# small logger that writes to phonebook.log in same directory; does NOT replace print()
logging.basicConfig(
    filename=os.path.join(os.path.dirname(__file__), "phonebook.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s",
)

DATABASE_FILE_PREFIX = "database"


class DataManager(ABC):
    """
    Abstract base class for data managers.
    """

    def __init__(self, database_location, file_type):
        """
        Initializes DataManager and loads file contents.
        """
        self.database_location = database_location
        self.file_type = file_type
        # attempt to load contents; if error, start empty
        try:
            self.file_contents = self.read_file_contents() or {}
        except Exception as e:
            logging.exception("Failed to read file contents during init: %s", e)
            self.file_contents = {}

    def __del__(self):
        """
        Ensure contents are written to storage on object destruction.
        """
        try:
            self.write_to_file()
        except Exception as e:
            # destructor should not raise
            logging.exception("Error during __del__ write_to_file: %s", e)

    @abstractmethod
    def read_file_contents(self):
        """
        Read file contents and return dict mapping phone -> name
        """
        pass

    @abstractmethod
    def write_to_file(self):
        """
        Write self.file_contents back to file
        """
        pass

    def store_info(self, phone_number, name):
        """
        Store a phone -> name mapping.
        """
        self.file_contents[phone_number] = name
        logging.info("Stored contact %s -> %s", phone_number, name)

    def retrieve_name_from_phone_number(self, phone_number):
        """
        Return name for phone_number or empty string if not present.
        """
        return self.file_contents.get(phone_number, "")

    def retrieve_phone_number_from_name(self, name):
        """
        Return list of phone numbers that map to name (can be empty).
        """
        return [pn for pn, nm in self.file_contents.items() if nm == name]

    def remove_contact_by_phone_number(self, phone_number):
        """
        Remove contact by phone number and return tuple (phone_number, name) or None.
        """
        res = self.file_contents.pop(phone_number, None)
        if res is not None:
            logging.info("Removed contact %s -> %s", phone_number, res)
            return (phone_number, res)

    def remove_contacts_by_name(self, contact_name):
        """
        Remove all contacts that have the given name. Returns list of removed tuples.
        """
        removed = []
        for pn in list(self.retrieve_phone_number_from_name(contact_name)):
            tup = self.remove_contact_by_phone_number(pn)
            if tup:
                removed.append(tup)
        return removed

    @property
    def database_file_path(self):
        """
        Full path to the database file (database.json or database.xml)
        """
        return os.path.join(
            self.database_location, f"{DATABASE_FILE_PREFIX}.{self.file_type}"
        )


class JsonDataManager(DataManager):
    """
    JSON-backed DataManager
    """

    def read_file_contents(self):
        """
        Read JSON file and return dictionary. If missing or malformed, return {}.
        """
        path = self.database_file_path
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as json_file:
                    data = json.load(json_file)
                    if isinstance(data, dict):
                        return data
                    logging.warning("JSON file did not contain a dict; starting empty.")
            except Exception as e:
                logging.exception("Error reading JSON file %s: %s", path, e)
        return {}

    def write_to_file(self):
        """
        Write file_contents to JSON file (pretty printed).
        """
        if not os.path.exists(self.database_location):
            try:
                os.makedirs(self.database_location, exist_ok=True)
            except Exception as e:
                logging.exception(
                    "Could not create directory %s: %s", self.database_location, e
                )
                raise
        json_data = json.dumps(self.file_contents, indent=4)
        try:
            with open(self.database_file_path, "w", encoding="utf-8") as outfile:
                outfile.write(json_data)
            logging.info("Wrote JSON database to %s", self.database_file_path)
        except Exception as e:
            logging.exception(
                "Failed to write JSON file %s: %s", self.database_file_path, e
            )
            raise


class XmlDataManager(DataManager):
    """
    XML-backed DataManager
    """

    def read_file_contents(self):
        """
        Parse XML file into a dict mapping phone -> name.
        """
        file_contents = {}
        path = self.database_file_path
        if os.path.exists(path):
            try:
                tree = ETree.parse(path)
                root = tree.getroot()
                for contact in root.iter("contact"):
                    pn_elem = contact.find("phonenumber")
                    name_elem = contact.find("name")
                    if pn_elem is not None and name_elem is not None:
                        phone_number = pn_elem.text or ""
                        name = name_elem.text or ""
                        file_contents[phone_number] = name
                return file_contents
            except Exception as e:
                logging.exception("Error parsing XML file %s: %s", path, e)
                return {}
        return file_contents

    def write_to_file(self):
        """
        Write database as pretty XML using minidom to pretty print.
        """
        if not os.path.exists(self.database_location):
            try:
                os.makedirs(self.database_location, exist_ok=True)
            except Exception as e:
                logging.exception(
                    "Could not create directory %s: %s", self.database_location, e
                )
                raise

        # if no contents, remove existing file (preserve tests behavior)
        if len(self.file_contents) == 0:
            if os.path.exists(self.database_file_path):
                try:
                    os.remove(self.database_file_path)
                    logging.info(
                        "Removed empty XML database file %s", self.database_file_path
                    )
                except Exception as e:
                    logging.exception(
                        "Failed to remove XML file %s: %s", self.database_file_path, e
                    )
            return

        root_element = ETree.Element("root")
        for phone_number, name in self.file_contents.items():
            contact_element = ETree.Element("contact")
            phone_number_element = ETree.Element("phonenumber")
            phone_number_element.text = phone_number
            name_element = ETree.Element("name")
            name_element.text = name
            contact_element.append(phone_number_element)
            contact_element.append(name_element)
            root_element.append(contact_element)

        try:
            xmlstr = minidom.parseString(ETree.tostring(root_element)).toprettyxml(
                indent="    "
            )
            with open(self.database_file_path, "wb") as xml_file:
                xml_file.write(xmlstr.encode("utf-8"))
            logging.info("Wrote XML database to %s", self.database_file_path)
        except Exception as e:
            logging.exception(
                "Failed to write XML file %s: %s", self.database_file_path, e
            )
            raise
