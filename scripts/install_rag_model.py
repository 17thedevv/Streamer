"""Download and verify only the pinned public E5 artifacts; no authenticated endpoints."""
import argparse
import os
from pathlib import Path
import shutil
from tempfile import NamedTemporaryFile
from urllib.request import urlopen

from src.retrieval.embedding import ASSETS, DEFAULT_DIRECTORY, MODEL_ID, REVISION, file_digest


def install(directory):
    directory.mkdir(parents=True, exist_ok=True)
    for name, expected in ASSETS.items():
        target = directory / name
        if target.exists():
            if not target.is_file() or file_digest(target) != expected:
                raise ValueError(f'Unexpected existing {name}; choose another model directory')
            print(f'{name} already verified', flush=True)
            continue
        url = f'https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/onnx/{name}'
        with NamedTemporaryFile(dir=directory, prefix=f'{name}.', suffix='.partial', delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            with urlopen(url, timeout=60) as response, temporary.open('wb') as output:
                shutil.copyfileobj(response, output, length=1024 * 1024)
            if file_digest(temporary) != expected:
                raise ValueError(f'Artifact checksum mismatch for {name}')
            os.replace(temporary, target)
            print(f'{name} verified ({target.stat().st_size:,} bytes)', flush=True)
        finally:
            temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model-dir', type=Path, default=DEFAULT_DIRECTORY)
    install(parser.parse_args().model_dir)
