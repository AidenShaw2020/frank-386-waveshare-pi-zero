"""Import verified local ROMs or fetch the two pinned upstream files."""
from pathlib import Path
import argparse
import hashlib
import urllib.request

BASE = "https://raw.githubusercontent.com/rh1tech/frank-386/0a662fe6189b567da37ea9c4f2a2ba79b8405643/386/"
ROMS = {
    "bios.bin": "54999d10d5460ac5c8df105ab73d812e80841245a629f510a72feec9623cb8d2",
    "vgabios.bin": "484e5b70263312379ee4b7d078741f0de6d93e762759ca1e4407b9dea08fedd2",
}


def obtain(source=None):
    result = {}
    for name, digest in ROMS.items():
        if source is None:
            print("Fetching", BASE + name, flush=True)
            with urllib.request.urlopen(BASE + name, timeout=60) as response:
                data = response.read(1024 * 1024)
        else:
            data = (Path(source) / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"{name}: unexpected version or corrupted file")
        result[name] = data
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--from-folder", type=Path)
    group.add_argument("--download", action="store_true")
    args = parser.parse_args()
    files = obtain(args.from_folder)
    args.destination.mkdir(parents=True, exist_ok=True)
    for name in files:
        dest = args.destination / name
        if dest.exists() and dest.read_bytes() != files[name]:
            raise FileExistsError(dest)
    for name, data in files.items():
        dest = args.destination / name
        if not dest.exists():
            with dest.open("xb") as stream:
                stream.write(data)
        print("Verified", name)

