#!/usr/bin/env python3
# /// script
# dependencies = [
#     "colorama",
# ]
# ///
"""Simple VSK file editor to adjust marker positions.

Runs a simple command line where VSK files can be loaded to display and modify marker
positions.
"""
import argparse
import cmd
import contextlib
import logging
import pathlib
import sys
import typing as t
import xml.etree.ElementTree as ET

import colorama


def style(style: str, text: str) -> str:
    """Apply colorama style on text and add reset code at the end."""
    return f"{style}{text}{colorama.Style.RESET_ALL}"


class VskEditor(cmd.Cmd):
    """VSK Editor: Update marker positions in Vicon VSK files."""

    intro = style(
        colorama.Fore.GREEN,
        (
            "VSK Editor: Update marker positions in Vicon VSK files\n"
            "Enter '?' for help.\n"
        ),
    )
    prompt = style(colorama.Fore.CYAN + colorama.Style.BRIGHT, "> ")
    vsk = None

    _PROMPT_FILENAME_LENGTH = 30

    def do_quit(self, _arg: str) -> bool:
        """Quit application."""
        return True

    def do_exit(self, _arg: str) -> bool:
        """Alias for quit."""
        return self.do_quit(_arg)

    def do_load(self, vsk_file: str) -> None:
        """Load VSK file."""
        self._vsk_path = pathlib.Path(vsk_file)

        self._tree = ET.parse(self._vsk_path)
        self.vsk = self._tree.getroot()

        # Add filename to prompt
        filename = self._vsk_path.name
        if len(filename) > self._PROMPT_FILENAME_LENGTH:
            crop_len = self._PROMPT_FILENAME_LENGTH - 3
            part_len = crop_len // 2 - 1
            filename = f"{filename[:part_len]}..{filename[-part_len:]}"
        self.prompt = style(colorama.Fore.CYAN + colorama.Style.BRIGHT, f"{filename}> ")

    def do_save(self, out_file: str) -> None:
        """Save VSK file.

        Args:
            out_file: Output path.  If not set, the current file is overwritten.
        """
        if not out_file:
            out_path = self._vsk_path
        else:
            out_path = pathlib.Path(out_file)

        if out_path.exists():
            print(f"File {out_path} already exists.  Do you want to overwrite it?")
            overwrite = input("Overwrite? [y/N]: ")
            if overwrite not in ("y", "Y", "yes"):
                return

        print(f"Write to file {out_path}.")
        self._tree.write(out_path, encoding="UTF-8", xml_declaration=True)

    def do_list_markers(self, _arg: str) -> None:
        """List names of all markers."""
        assert self.vsk is not None
        for m in get_marker_names(self.vsk):
            print(m)
        print()

    def do_show_all_markers(self, _arg: str) -> None:
        """Show positions of all markers."""
        assert self.vsk is not None
        for m in get_marker_names(self.vsk):
            self.do_show_marker(m)

    def do_show_marker(self, marker_name: str = "") -> None:
        """Show position of the specified marker.

        Args:
            marker_name: Name of the marker.  If not specified, a prompt for selecting a
            marker is shown.
        """
        assert self.vsk is not None

        if not marker_name:
            marker_name = self.select_marker()

        pos = get_marker_position(self.vsk, marker_name)

        print(f"{marker_name}:")
        print("  x: {x}\n  y: {y}\n  z: {z}".format(**pos))
        print()

    def do_update_position(self, marker_name: str = "") -> None:
        """Update marker position.

        Args:
            marker_name: Name of the marker.  If not specified, a prompt for selecting a
            marker is shown.
        """
        assert self.vsk is not None

        if not marker_name:
            marker_name = self.select_marker()

        print("Enter new positions (leave empty to keep current value)")

        fmt = "./Parameters/Parameter[@NAME='{}_{}']"
        for axis in "xyz":
            xpath = fmt.format(marker_name, axis)
            node = self.vsk.find(xpath)
            assert node is not None, f"No parameter {xpath} found"

            old_val = node.attrib["VALUE"]
            new_val = prompt_float(axis, float(old_val))

            node.attrib["VALUE"] = str(new_val)
            node.attrib["PRIOR"] = str(new_val)

    def select_marker(self) -> str:
        """Select one of the markers of the loaded file using an interactive prompt.

        Returns:
            Name of the selected marker.
        """
        assert self.vsk is not None
        print("Select Marker:")
        markers = get_marker_names(self.vsk)
        for i, m in enumerate(markers):
            print(f"  {i}: {m}")
        print()
        while True:
            try:
                marker_idx = int(input("Enter marker index: "))
                if marker_idx < 0 or marker_idx >= len(markers):
                    raise ValueError("Out of range")

                print()
                return markers[marker_idx]
            except ValueError as e:
                print(f"Invalid input: {e}")


def get_marker_names(root: ET.Element) -> t.List[str]:
    """Get list of marker names."""
    names = []
    for node in root.findall("./Parameters/Parameter"):
        name = node.attrib["NAME"]
        names.append(name[:-2])

    # convert to dict with fromkeys to get rid of duplicates while preserving order
    names = list(dict.fromkeys(names).keys())
    return names


def get_marker_position(root: ET.Element, marker_name: str) -> t.Dict[str, float]:
    """Get x,y,z-position of a marker."""
    pos = {}
    fmt = "./Parameters/Parameter[@NAME='{}_{}']"
    for axis in "xyz":
        xpath = fmt.format(marker_name, axis)
        node = root.find(xpath)
        assert node is not None, f"No parameter {xpath} found"

        pos[axis] = float(node.attrib["VALUE"])

    return pos


def prompt_float(name: str, default: float) -> float:
    """Prompt for float value.  Default is used on empty input."""
    input_val = input(f"{name} [{default}]: ")
    if input_val == "":
        val = default
    else:
        try:
            val = float(input_val)
        except ValueError as e:
            print(f"Invalid input: {e}")
            val = prompt_float(name, default)

    return val


def main() -> int:
    """Run application."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vsk_file", type=pathlib.Path, help="Path to the VSK file.")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Enable verbose output."
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="[%(asctime)s] [%(name)s | %(levelname)s] %(message)s",
    )

    app = VskEditor()
    app.do_load(args.vsk_file)
    app.cmdloop()

    return 0


if __name__ == "__main__":
    colorama.init()

    with contextlib.suppress(KeyboardInterrupt):
        sys.exit(main())
