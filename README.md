# Git Large File Guard

A lightweight Python automation tool that scans a Git project for large files, automatically adds files exceeding a configurable size limit to `.gitignore`, and simplifies the Git commit workflow.

## Overview

Large files can easily end up in Git repositories, especially in projects involving GIS datasets, binary files, generated assets, and local development resources.

**Git Large File Guard** helps prevent this by scanning the project directory and its subdirectories before committing changes.

The script identifies files larger than 50 MB, adds their relative paths to `.gitignore` if they are not already present, stages the project changes, and creates a Git commit using a user-provided commit message.

## Features

- Recursive scanning of project directories and subdirectories
- Automatic detection of files larger than 50 MB
- File size reporting in KB and MB
- Automatic addition of large file paths to `.gitignore`
- Duplicate `.gitignore` entry prevention
- Automatic Git staging
- Interactive commit message input
- UTF-8 support for file paths and terminal output
- Lightweight implementation using Python standard libraries

## How It Works

1. Determines the directory containing the Python script.
2. Scans files recursively within the project directory.
3. Skips the `.git` directory.
4. Reports the sizes of files larger than 1 KB.
5. Detects files exceeding the 50 MB threshold.
6. Adds their relative paths to `.gitignore`.
7. Requests a commit message from the user.
8. Runs `git add .` to stage project changes.
9. Creates a commit using the supplied message.

## Requirements

- Python 3.8 or later
- Git installed and accessible from the command line
- An initialized Git repository

## Usage

Clone your repository or navigate to an existing Git project.

Place `app.py` in the root directory of the repository.

Run the script:

```bash
python app.py
```

Enter your commit message when prompted:

```text
Commit message: Add GIS analysis workflow
```

The script will scan the project, update `.gitignore` if necessary, stage changes, and create a commit.

## Configuration

The file size threshold is defined in the source code:

```python
LIMIT_BYTES = 50 * MB
```

To change the threshold, modify this value.

For example, to use a 100 MB limit:

```python
LIMIT_BYTES = 100 * MB
```

## Use Cases

This tool is particularly useful for:

- GIS projects containing GeoPackage, shapefile, and raster datasets
- Python development repositories
- Projects with large generated files
- Personal repositories where a lightweight Git workflow is preferred
- Reducing accidental inclusion of large local resources in commits

## Limitations

- The tool uses `.gitignore` to prevent unwanted files from being staged; it does not remove files already tracked by Git.
- Files are staged using `git add .`, so all other eligible changes in the repository are also staged.
- The script creates a commit but does not push changes to a remote repository.
- The current implementation uses a 50 MB file size threshold.

## Technologies

- Python
- Git
- pathlib
- subprocess

## Project Goal

Build a simple and practical developer utility that improves repository hygiene and reduces the risk of accidentally committing large files.

