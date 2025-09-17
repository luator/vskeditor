# vskeditor

Easy editing of marker positions in Vicon object files (`*.vsk`).
Okay, maybe not easy but at least much easier than editing the file manually :).

Why do we need this?  Because in robotics, we often have CAD data of objects with
exactly defined marker positions w.r.t. a defined object origin.
Unfortunately, Vicon doesn't seem to provide an easy way to create such objects for
their Tracker software.
So the common approach is to

1. create the object in the Vicon Tracker by selecting the markers, 
2. edit the resulting VSK file to enter the correct marker positions w.r.t. the desired
   object origin, and
3. re-import the modified file into Vicon Tracker

The purpose of this tool is to aid in step 2.


## Features

Load a VSK file, list marker names and their positions, update positions and save the
file.


## Installation / Requirements

vskeditor is just a single standalone script, so you can run it directly.  However, it
uses colorama, so that needs to be installed in your environment:
```
$ pip install colorama
```

Alternative, you can run the script with [uv](https://docs.astral.sh/uv/) and don't need
to worry about dependencies:
```
$ uv run ./vskeditor.py
```


## How to use

```
$ ./vskeditor.py <path to object.vsk>
```

This opens an interactive prompt.  Enter "?" for a list of all commands and "help
<command name>" for more information on the specific command.

Typical procedure is to first list all markers by their name:
```
object.vsk> list_markers
```
Then for each marker, call
```
object.vsk> update_position <marker name>
```
and enter the desired x/y/z positions.

Finally, save with
```
object.vsk> save <output path>
```
