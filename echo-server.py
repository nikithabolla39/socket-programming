import os
import socket
import time

# Creating a socket.
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.bind((socket.gethostname(), 22222))
sock.listen(5)
print("Host Name: ", sock.getsockname())

# Accepting the connection.
client, addr = sock.accept()

# Getting file details.
file_path = "c:\\Users\\Admin\\Downloads\\sample_video_sent.mp4"
file_name = os.path.basename(file_path)
file_size = os.path.getsize(file_path)

# Sending file_name and detail.
client.send(file_name.encode())
client.send(str(file_size).encode())

# Opening file and sending data.
with open(file_path, "rb") as file:
    c = 0
    # Starting the time capture.
    start_time = time.time()

    # Running loop while c != file_size.
    while c <= file_size:
        data = file.read(1024)
        if not data:
            break
        client.sendall(data)
        c += len(data)

    # Ending the time capture.
    end_time = time.time()

print("File Transfer Complete. Total time: ", end_time - start_time)
# Closing the socket.
sock.close()
