def get_magic_bytes(file_path, num_bytes=16):
    try:
        with open(file_path, "rb") as file:
            magic_bytes = file.read(num_bytes)
        return magic_bytes.hex()
    except Exception as e:
        return str(e)

file_path = "c:\\Users\\Admin\\Downloads\\sample_video_sent.mp4"  # Replace with the path to your file
magic_bytes = get_magic_bytes(file_path)
print(f"Magic Bytes: {magic_bytes}")
