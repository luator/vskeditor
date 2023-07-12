#!/usr/bin/env python3
"""Prototype VSK file editor."""
import argparse
import cmd
import contextlib
import logging
import pathlib
import sys
import typing as t
import xml.etree.ElementTree as ET  # noqa: N817


class VskEditor(cmd.Cmd):
    """VSK Editor: Update marker positions in Vicon VSK files."""

    intro = "VSK Editor: Update marker positions in Vicon VSK files"
    prompt = "> "
    vsk = None

    _PROMPT_FILENAME_LENGTH = 20

    def do_quit(self, _arg: str) -> bool:
        """Quit application."""
        return True

    def do_exit(self, _arg: str) -> bool:
        """Alias for quit."""
        return self.do_quit(_arg)

    def do_load(self, vsk_file: str) -> None:
        """Load VSK file."""
        vsk_path = pathlib.Path(vsk_file)

        tree = ET.parse(vsk_path)
        self.vsk = tree.getroot()

        # Add filename to prompt
        filename = vsk_path.name
        if len(filename) > self._PROMPT_FILENAME_LENGTH:
            crop_len = self._PROMPT_FILENAME_LENGTH - 3
            filename = "..." + filename[-crop_len:]
        self.prompt = f"{filename}> "

    def do_list_markers(self, _arg: str) -> None:
        """List names of all markers."""
        assert self.vsk
        for m in get_marker_names(self.vsk):
            print(m)
        print()

    def do_show_position(self, marker_name: str = "") -> None:
        """Show position of the specified marker.

        Args:
            marker_name: Name of the marker.  If not specified, a prompt for selecting a
            marker is shown.
        """
        assert self.vsk
        pos = {}

        if not marker_name:
            marker_name = self.select_marker()

        fmt = "./Parameters/Parameter[@NAME='{}_{}']"
        for axis in ("x", "y", "z"):
            xpath = fmt.format(marker_name, axis)
            node = self.vsk.find(xpath)
            assert node is not None, f"No parameter {xpath} found"

            pos[axis] = node.attrib["VALUE"]

        print()
        print(marker_name)
        print("  x: {x}\n  y: {y}\n  z: {z}".format(**pos))
        print()

    def select_marker(self) -> str:
        """Select one of the markers of the loaded file using an interactive prompt.

        Returns:
            Name of the selected marker.
        """
        assert self.vsk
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
    with contextlib.suppress(KeyboardInterrupt):
        sys.exit(main())
