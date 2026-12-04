import socket
import os
import time
import zipfile

def decompress_received_large_file(compressed_file_path):
    # Decompress the received large file
    output_dir = "received_files"  # Create a directory to store received files
    os.makedirs(output_dir, exist_ok=True)

    with zipfile.ZipFile(compressed_file_path, "r") as zipf:
        zipf.extractall(output_dir)

def start_server(host, port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Server listening on {host}:{port}")

    while True:
        client_socket, client_address = server_socket.accept()
        print(f"Accepted connection from {client_address}")
        handle_client(client_socket)

    #client_socket.close()
    

def handle_client(client_socket):
    # Receive and save the file data here
    file_size = int(client_socket.recv(1024).decode())
    client_socket.send("ACK".encode())  # Send acknowledgment

    received_data = b""
    while len(received_data) < file_size:
        data = client_socket.recv(1024)
        received_data += data
    # Determine the file type based on its magic bytes or other information
    file_extension = determine_file_extension(received_data)

    if file_extension:
        # Save received_data to a file with the appropriate extension
        timestamp = int(time.time())
        file_name = f"received_file_{timestamp}.{file_extension}"
        with open(file_name, "wb") as file:
            file.write(received_data)
        print(f"Saved file as {file_name}")
        print(os.path.abspath(file_name))
    else:
        print("File type not recognized. File not saved.")
        
    if file_extension=="zip":
        decompress_received_large_file(file_name)
    client_socket.send("File received successfully".encode())
    client_socket.close()

def determine_file_extension(file_data):
    # You can implement logic to determine the file type based on magic bytes,
    # file headers, or other information.
    # For simplicity, we're assuming that file_data contains the complete file.
    # You may need to use external libraries or more advanced methods for accurate detection.
    if file_data.startswith(b"\xFF\xD8\xFF\xE0"):  # JPEG magic bytes
        return "jpg"
    elif file_data.startswith(b"\x49\x44\x33"):  # MP3 magic bytes
        return "mp3"
    elif file_data.startswith(b"\x00\x00\x00\x20\x66\x74\x79\x70"):  # MP4 magic bytes
        return "mp4"
    elif file_data.startswith(b"\x50\x4B\x03\x04"):  # MP4 magic bytes
        return "zip"
    else:
        return None

if __name__ == "__main__":
    host = "0.0.0.0"  # Bind to all available network interfaces
    port = 12345  # Change to your desired port
    start_server(host, port)
