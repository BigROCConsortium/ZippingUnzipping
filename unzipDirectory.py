import os
from pathlib import Path
from zipfile import ZipFile
from tqdm import tqdm


def unzip_files(root_path: str, *, exclude_pattern: str | None = None) -> list[str]:
    """
    Unzips all .zip files in the specified root path if the target directory doesn't exist.

    Args:
        root_path: The directory containing zip files to extract
        exclude_pattern: Optional pattern to exclude zip files (e.g., 'backup')

    Returns:
        List of paths to newly created directories
    """
    root = Path(root_path)

    if not root.exists() or not root.is_dir():
        raise ValueError(f"Path '{root_path}' does not exist or is not a directory")

    # First, build list of zip files to extract
    zips_to_extract = []

    for item in root.iterdir():
        # Skip if not a zip file
        if not item.is_file() or item.suffix.lower() != '.zip':
            continue

        # Skip if matches exclusion pattern
        if exclude_pattern and exclude_pattern in item.name:
            continue

        # Determine target directory name (remove .zip extension)
        target_dir = root / item.stem

        # Check if directory already exists
        if target_dir.exists():
            continue

        zips_to_extract.append((item, target_dir))

    # Early return if nothing to unzip
    if not zips_to_extract:
        print("No zip files to extract (all already extracted or no zip files found)")
        return []

    print(f"Found {len(zips_to_extract)} zip file{'s' if len(zips_to_extract) != 1 else ''} to extract\n")

    extracted_dirs = []

    # Process with progress bar
    with tqdm(zips_to_extract, desc="Extracting zips", unit="file") as pbar:
        for zip_path, target_dir in pbar:
            pbar.set_description(f"Extracting '{zip_path.name}'")

            try:
                # Create target directory
                target_dir.mkdir(parents=True, exist_ok=True)

                # Extract the zip file
                with ZipFile(zip_path, 'r') as zipf:
                    zipf.extractall(target_dir)

                extracted_dirs.append(str(target_dir))
                pbar.set_postfix_str(f"✓ {target_dir.name}/")

            except Exception as e:
                pbar.set_postfix_str(f"✗ Error: {str(e)[:50]}")
                # Clean up partial extraction if it exists
                if target_dir.exists():
                    try:
                        # Remove the directory and its contents
                        import shutil
                        shutil.rmtree(target_dir)
                    except Exception:
                        pass  # Best effort cleanup

    print(f"\nCompleted: {len(extracted_dirs)}/{len(zips_to_extract)} file(s) successfully extracted")

    return extracted_dirs


# Example usage
if __name__ == "__main__":
    # Unzip all files in the current folder
    extracted = unzip_files(".", exclude_pattern="backup")

    if extracted:
        print("\nExtracted directories:")
        for directory in extracted:
            print(f"  - {directory}/")