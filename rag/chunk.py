from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Union


def read_data():
    """
    read file story.md all the content
    return a list of lines
    """
    file_path = Path(__file__).parent / "story.md"
    if not file_path.exists():
        raise FileNotFoundError(f"File {file_path} does not exist.")
    
    with file_path.open("r", encoding="utf-8") as file:
        return file.read()
    
def read_story_chunks():
    """
    read file story.md and return a list of chunks
    each chunk is a list of lines
    """
    content = read_data()
    chunks = content.split("\n\n")  # Split by double newlines to get chunks

    # if the chunk starts with #, it means it's a header
    # and we want to combine it with the next chunk
    headers = ''
    result_chunks = []
    for chunk in chunks:
        if chunk.startswith("#"):
            headers += chunk + "\n"
        else:
            result_chunks.append(headers + chunk)
            headers = ''  # Reset headers after combining with a chunk

    print(f"Total chunks found: {len(result_chunks)}")
    return result_chunks


def main():
    for chunk in read_story_chunks():
        print(chunk)
        print("-" * 40)


if __name__ == "__main__":
    main()

