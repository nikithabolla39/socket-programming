# Multimedia Sharing Application

A file-sharing app that transfers images, audio, video and large files between two machines on the same network using TCP sockets in Python. It compares single-threaded and multi-threaded transfers, shows a live progress bar, and compresses large files before sending.

Built as a course project for CSN-503 Advanced Computer Networks, IIT Roorkee (Group 7).

## Features

- **TCP file transfer** between a sender (client) and a receiver (server).
- **Single-threaded vs multi-threaded sending**, with the time taken printed for each so the two can be compared.
- **Large-file mode**: the file is zipped (`ZIP_DEFLATED`) before sending and unzipped on arrival.
- **Progress tracker** in the terminal using `tqdm`.
- **File type detection** on the receiver from the file's magic bytes (JPEG, MP3, MP4, ZIP).
- **Simple desktop UI** (Tkinter) to pick files and choose how to send them.

## Repository layout

| Path | What it is |
|------|------------|
| `code_files/sender.py` | Sender with the Tkinter UI |
| `code_files/receiver.py` | Receiver (server) |
| `data_files/` | Sample image, audio and video used in the demo |
| `magicbytes.py` | Helper that prints the first 16 bytes of a file as hex |
| `echo-server.py`, `echo-client.py` | Early single-file transfer prototype (port 22222) |
| `helper.txt` | Original run notes |
| `Report.pdf`, `final ppt.pptx` | Project report and slides |

## Requirements

- Python 3.8 or later
- `tqdm` (everything else is in the standard library)

```bash
pip install tqdm
```

## How to run

1. Find the receiver machine's IP address (`ipconfig` on Windows, `ifconfig` on macOS/Linux).
2. In `code_files/sender.py`, set `host` in the `__main__` block to that IP. The port is `12345` on both sides.
3. Start the receiver:

   ```bash
   cd code_files
   python -u receiver.py
   ```

   It prints `Server listening on 0.0.0.0:12345`.
4. In a second terminal (or on the other machine), start the sender:

   ```bash
   cd code_files
   python sender.py
   ```

5. In the window that opens, click **Add File** once per file, then one of:
   - **Send Files (Single Thread)** – sends the files one after another.
   - **Send Files (Multi Thread)** – sends each file on its own thread.
   - **Send Large File** – zips the first file in the list and sends the zip.

Received files are saved in the folder the receiver was started from, named `received_file_<timestamp>.<ext>`. Zip files are also extracted into `received_files/`.

To run both sides on one machine, use that machine's own IP (or `127.0.0.1`) as `host`. On two machines, the firewall on the receiver must allow incoming connections on port 12345.

## Sample data

`data_files/` holds the three files used in the demo:

| File | Size |
|------|------|
| `sample_image.jpg` | 8 KB |
| `sample_audio.mp3` | 51 KB |
| `sample_video.mp4` | 2.8 MB |

The 1 GB file used for the large-file demo is not in the repository because of its size. It was a file of zeros, so you can create one yourself:

```bash
# Windows
fsutil file createnew sample_large_file.bin 1048576000
# macOS
mkfile -n 1000m sample_large_file.bin
# Linux
truncate -s 1000M sample_large_file.bin
```

## How it works

1. The sender opens a TCP connection per file and sends the file size.
2. The receiver replies `ACK`.
3. The sender sends the file in 1024-byte chunks, updating the progress bar per chunk.
4. The receiver reads until it has the full size, detects the type from the first bytes, saves the file and replies `File received successfully`.

## Known limitations

- Only JPEG, MP3, MP4 and ZIP files are recognised; anything else is received but not saved.
- Saved file names use a one-second timestamp, so two files that finish in the same second overwrite each other.
- The receiver handles one connection at a time, so multi-threaded sends are queued on the receiving side.
- Each file is read fully into memory on both sides.

See `Report.pdf` for the full write-up, sequence diagrams and results.
