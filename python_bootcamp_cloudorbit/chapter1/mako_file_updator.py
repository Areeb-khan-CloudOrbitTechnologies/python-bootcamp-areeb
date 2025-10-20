"""
MakoFileUpdator
-----------------------
Updates .mako template files with command-line arguments and saves them to an output directory.

Example Usage
-------------
python mako_file_updator.py --input_path input \
                             --output_path output \
                             --phone_number 12345 \
                             --event_name python_book_club
"""

import argparse
import os
from os import listdir
from mako.template import Template


class MakoFileUpdator:
    """
    Updates .mako files with the provided phone number and event name.
    """

    def __init__(self):
        self._args = self.parse_command_line_args()
        self.input_path = self._args.input_path
        self.output_path = self._args.output_path
        self.phone_number = self._args.phone_number
        self.event_name = self._args.event_name

    def parse_command_line_args(self):
        parser = argparse.ArgumentParser(
            description="Update .mako files with phone number and event name"
        )
        parser.add_argument(
            "--input_path", required=True, help="Directory containing .mako files"
        )
        parser.add_argument(
            "--output_path", required=True, help="Directory to save rendered files"
        )
        parser.add_argument(
            "--phone_number", required=True, help="Phone number for placeholders"
        )
        parser.add_argument(
            "--event_name", required=True, help="Event name for placeholders"
        )
        return parser.parse_args()

    def update(self):
        """
        Reads .mako files from input directory, replaces placeholders, and writes output files.
        """
        if not os.path.exists(self.input_path):
            print(f"Error: Input folder '{self.input_path}' does not exist.")
            print(
                "Please create the folder and add .mako files before running the script."
            )
            return

        # Create output directory if it doesn't exist
        os.makedirs(self.output_path, exist_ok=True)

        for filename in listdir(self.input_path):
            if not filename.endswith(".mako"):
                continue

            input_file_path = os.path.join(self.input_path, filename)
            with open(input_file_path, "r") as f:
                content = f.read()

            template = Template(content)
            rendered_content = template.render(
                INDIA_PHONE_NUMBER=self.phone_number, EVENT_NAME=self.event_name
            )

            # Determine output filename
            name, ext = os.path.splitext(filename)
            output_file_name = name + (".txt" if not name.endswith(".csv") else "")

            output_file_path = os.path.join(self.output_path, output_file_name)
            with open(output_file_path, "w") as f:
                f.write(rendered_content)

        print(f"✅ Finished updating .mako files. Output saved in '{self.output_path}'")


if __name__ == "__main__":
    updater = MakoFileUpdator()
    updater.update()
