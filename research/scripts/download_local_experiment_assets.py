"""Fetch public, pinned local inference assets without touching research inputs."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import time
from urllib.request import Request, urlopen


FILES = {
    "runner": ("llama-b12910-bin-win-vulkan-x64.zip", 37989521,
               "7d4a55a05605d63001516353adf475eebadf104f92ce6d23114098571c4f1b5d",
               "https://github.com/ggml-org/llama.cpp/releases/download/b12910/llama-b12910-bin-win-vulkan-x64.zip?download=true"),
    "base": ("qwen2.5-0.5b-instruct-q4_k_m.gguf", 491400032,
             "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db",
             "https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf?download=true"),
    "judge": ("qwen3-4b-instruct-q4_k_m.gguf", 2497280256,
              "7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5",
              "https://huggingface.co/Qwen/Qwen3-4B-GGUF/resolve/bc640142c66e1fdd12af0bd68f40445458f3869b/Qwen3-4B-Q4_K_M.gguf?download=true"),
}


def download(folder, asset, workers):
    name, size, expected_hash, url = FILES[asset]
    target = folder / name
    if target.exists() and target.stat().st_size == size:
        with target.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() == expected_hash:
                print(f"{asset}: existing checksum verified", flush=True)
                return
    folder.mkdir(parents=True, exist_ok=True)
    chunk_dir = folder / (name + ".parts")
    chunk_dir.mkdir(exist_ok=True)
    span = 4 * 1024 ** 2
    starts = range(0, size, span)

    def grab(start):
        stop = min(start + span, size) - 1
        local = chunk_dir / str(start)
        if local.exists() and local.stat().st_size == stop - start + 1:
            return local
        for attempt in range(4):
            try:
                req = Request(url, headers={"Range": f"bytes={start}-{stop}", "Accept": "application/octet-stream",
                                           "User-Agent": "HAU-EXAM Research Asset Download"})
                with urlopen(req, timeout=35) as response:
                    if response.headers.get("Content-Range", "") != f"bytes {start}-{stop}/{size}":
                        raise ValueError("remote range did not match")
                    data = response.read()
                if len(data) != stop - start + 1:
                    raise ValueError("incomplete remote range")
                local.write_bytes(data)
                return local
            except (OSError, ValueError) as exc:
                if attempt == 3:
                    raise RuntimeError(f"{asset} range {start}-{stop}: {type(exc).__name__}") from None
                time.sleep(1 + attempt)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        for count, _ in enumerate(pool.map(grab, starts), 1):
            if count % 10 == 0 or count == len(starts):
                print(f"{asset}: {count}/{len(starts)} ranges", flush=True)
    digest = hashlib.sha256()
    temporary = folder / (name + ".incomplete")
    with temporary.open("wb") as stream:
        for start in starts:
            data = (chunk_dir / str(start)).read_bytes()
            digest.update(data)
            stream.write(data)
    if digest.hexdigest() != expected_hash:
        raise ValueError(f"{asset} SHA-256 differs from the publisher's checksum")
    temporary.replace(target)
    print(f"{asset}: verified SHA-256 {expected_hash}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("asset", choices=FILES)
    parser.add_argument("--workers", type=int, default=8)
    options = parser.parse_args()
    download(options.directory, options.asset, options.workers)
