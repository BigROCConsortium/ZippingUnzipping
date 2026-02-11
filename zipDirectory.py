import os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from tqdm import tqdm


def zip_directories(root_path: str, *, exclude_pattern: str | None = None) -> list[str]:
    """
    Zips all subdirectories in the specified root path that don't already have a .zip file.

    Args:
        root_path: The directory containing folders to zip
        exclude_pattern: Optional pattern to exclude folders (e.g., '__pycache__')

    Returns:
        List of paths to newly created zip files
    """
    root = Path(root_path)

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Path '{root_path}' does not exist or is not a directory")

    # First, build list of directories to zip
    dirs_to_zip = []

    for item in root.iterdir():
        # Skip if not a directory
        if not item.is_dir():
            continue

        # Skip if matches exclusion pattern
        if exclude_pattern and exclude_pattern in item.name:
            continue

        # Check if corresponding zip file already exists
        zip_path = root / f"{item.name}.zip"
        if zip_path.exists():
            continue

        dirs_to_zip.append((item, zip_path))

    # Early return if nothing to zip
    if not dirs_to_zip:
        print("No directories to zip (all already have .zip files or no directories found)")
        return []

    print(f"Found {len(dirs_to_zip)} director{'y' if len(dirs_to_zip) == 1 else 'ies'} to zip\n")

    created_zips = []

    # Process with progress bar
    with tqdm(dirs_to_zip, desc="Zipping folders", unit="folder") as pbar:
        for item, zip_path in pbar:
            pbar.set_description(f"Zipping '{item.name}'")

            try:
                with ZipFile(zip_path, 'w', ZIP_DEFLATED) as zipf:
                    # Walk through the directory tree
                    for file_path in item.rglob('*'):
                        if file_path.is_file():
                            # Add file to zip with relative path
                            arcname = file_path.relative_to(root)
                            zipf.write(file_path, arcname)

                created_zips.append(str(zip_path))
                pbar.set_postfix_str(f"✓ {zip_path.name}")

            except Exception as e:
                pbar.set_postfix_str(f"✗ Error: {e}")
                # Clean up partial zip file if it exists
                if zip_path.exists():
                    zip_path.unlink()

    print(f"\nCompleted: {len(created_zips)}/{len(dirs_to_zip)} folder(s) successfully zipped")

    return created_zips


# Example usage
if __name__ == "__main__":
    # Zip all directories in the current folder
    created = zip_directories("M:\CANC\RADONC\BMAnderson\DicomExport", exclude_pattern="__pycache__")

    print(f"\nCompleted: {len(created)} folder(s) zipped")