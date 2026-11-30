# scripts/make_zip_chunks.py — Создание ZIP-архивов (чанков) для быстрой серверной распаковки
import json
import os
import sys
import zipfile


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    if len(sys.argv) < 3:
        print("Usage: python make_zip_chunks.py <input_manifest.json> <output_dir>", file=sys.stderr)
        sys.exit(1)

    manifest_path = sys.argv[1]
    out_dir = sys.argv[2]
    max_zip_bytes = int(sys.argv[3]) if len(sys.argv) > 3 else 30 * 1024 * 1024
    max_raw_bytes = int(sys.argv[4]) if len(sys.argv) > 4 else 90 * 1024 * 1024
    max_files = int(sys.argv[5]) if len(sys.argv) > 5 else 2500

    with open(manifest_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    os.makedirs(out_dir, exist_ok=True)

    chunks = []
    chunk_idx = 0
    zf = None
    zip_path = ""
    chunk_files = []
    raw_bytes = 0

    def close_chunk():
        nonlocal zf, zip_path, chunk_files, raw_bytes
        if zf is not None:
            zf.close()
            chunks.append({
                "zipPath": zip_path,
                "zipSize": os.path.getsize(zip_path),
                "rawSize": raw_bytes,
                "relPaths": chunk_files,
            })
            zf = None
            zip_path = ""
            chunk_files = []
            raw_bytes = 0

    def open_next_chunk():
        nonlocal chunk_idx, zf, zip_path, chunk_files, raw_bytes
        chunk_idx += 1
        zip_path = os.path.join(out_dir, f"deploy_chunk_{chunk_idx}.zip")
        zf = zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6)
        chunk_files = []
        raw_bytes = 0

    for item in entries:
        abs_path = item["absPath"]
        rel_path = item["relPath"].replace("\\", "/").lstrip("/")
        f_size = os.path.getsize(abs_path)

        if zf is None:
            open_next_chunk()
        elif len(chunk_files) >= max_files or (raw_bytes + f_size > max_raw_bytes and len(chunk_files) > 0):
            close_chunk()
            open_next_chunk()

        zf.write(abs_path, arcname=rel_path)
        chunk_files.append(rel_path)
        raw_bytes += f_size

        # Проверяем размер архива на диске периодически или после крупных файлов
        if f_size > 512 * 1024 or len(chunk_files) % 50 == 0:
            zf.fp.flush()
            if os.path.getsize(zip_path) >= max_zip_bytes:
                close_chunk()

    close_chunk()

    out_meta = os.path.join(out_dir, "chunks_meta.json")
    with open(out_meta, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(out_meta)


if __name__ == "__main__":
    main()

