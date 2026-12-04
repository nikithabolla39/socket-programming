import socket
import threading
import time
import zipfile
import os
import sys
from tqdm import tqdm
import tkinter as tk
from tkinter import filedialog
from tkinter import ttk
from functools import partial





def send_file(host, port, file_path):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))
    with open(file_path, "rb") as file:
        file_data = file.read()
    file_size = len(file_data)
    # Send the file size first
    client_socket.send(str(len(file_data)).encode())

    # Wait for acknowledgment from the server
    ack = client_socket.recv(1024).decode()  # Add error handling here
    if ack == "ACK":
        # Send the file data in chunks with a TQDM progress bar
        chunk_size = 1024
        num_chunks = (file_size + chunk_size - 1) // chunk_size  # Calculate the number of chunks

        # Initialize the TQDM progress bar
        progress_bar = tqdm(total=num_chunks, desc="Sending File", unit="chunk", dynamic_ncols=True)

        for i in range(0, len(file_data), chunk_size):
            time.sleep(0.0001)
            chunk = file_data[i:i + chunk_size]
            client_socket.send(chunk)
            progress_bar.update(1)  # Update the progress bar for each chunk

        # Close the TQDM progress bar
        progress_bar.close()

        print("\nFile sent successfully")
        # Wait for a final message from the server
        server_response = client_socket.recv(1024).decode()
        print(f"Server says: {server_response}")
    else:
        print("\nReceiver has not received the file size")

    # Close the socket after sending
    client_socket.close()

def compress_and_send_large_file(host, port, file_path):
    try:
        # Compress the large file
        start_time = time.time()
        compressed_file_path = f"{file_path}.zip"
        with zipfile.ZipFile(compressed_file_path, "w", zipfile.ZIP_DEFLATED) as zipf:
            zipf.write(file_path, os.path.basename(file_path))

        # Send the compressed file
        send_file(host, port, compressed_file_path)
        print(f"Sending the large file took {time.time() - start_time} seconds")

    except Exception as e:
        print(f"Error during compression and sending: {e}")

def send_files_multithreaded(host, port, file_list):
    start_time = time.time()
    threads = []
    for file_path in file_list:
        thread = threading.Thread(target=send_file, args=(host, port, file_path))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()
    print(f"Multithreading took {time.time() - start_time} seconds")

def send_files_singlethreaded(host, port, file_list):
    start_time = time.time()
    for file_path in file_list:
        send_file(host, port, file_path)
    print(f"Single threading took {time.time() - start_time} seconds")


class FileSenderUI:
    def __init__(self, host, port):
        self.host = host
        self.port = port

        self.root = tk.Tk()
        self.root.title("File Sender")

        self.file_list = []
        
        self.create_ui()

    def create_ui(self):
        tk.Label(self.root, text="Select Files to Send:").pack(pady=10)

        tk.Button(self.root, text="Add File", command=self.add_file).pack(pady=5)
        tk.Button(self.root, text="Send Files (Single Thread)", command=self.send_files_single_threaded).pack(pady=5)
        tk.Button(self.root, text="Send Files (Multi Thread)", command=self.send_files_multi_threaded).pack(pady=5)
        tk.Button(self.root, text="Send Large File", command=self.send_large_file).pack(pady=10)

    def add_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            self.file_list.append(file_path)
            tk.Label(self.root, text=f"Selected: {file_path}").pack()

    def send_files_single_threaded(self):
        send_files_singlethreaded(self.host, self.port, self.file_list)

    def send_files_multi_threaded(self):
        send_files_multithreaded(self.host, self.port, self.file_list)

    def send_large_file(self):
        if self.file_list:
            large_file_path = self.file_list[0]  # Assuming the large file is the first in the list
            compress_and_send_large_file(self.host, self.port, large_file_path)
        else:
            tk.messagebox.showerror("Error", "No file selected for large file transfer.")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    host = "10.81.71.107"  # Replace with the receiver's IP address
    port = 12345  # Replace with the receiver's port
    # file_list = ["c:\\Users\\Admin\\Downloads\\sample_image.jpg", 
    #              "c:\\Users\\Admin\\Downloads\\sample_audio.mp3", 
    #              "c:\\Users\\Admin\\Downloads\\sample_video.mp4"]  # Replace with your file paths
    
    # # Measure time for single threading
    # start_time = time.time()
    # send_files_singlethreaded(host, port, file_list)
    # print(f"Single threading took {time.time() - start_time} seconds")

    # # Measure time for multithreading
    # start_time = time.time()
    # send_files_multithreaded(host, port, file_list)
    # print(f"Multithreading took {time.time() - start_time} seconds")

    # large_file_path = "c:\\Users\\Admin\\Downloads\\sample_large_file.bin"  # Replace with the path to your large file

    # # Measure time for sending the large file via single threading
    # start_time = time.time()
    # compress_and_send_large_file(host, port, large_file_path)
    # print(f"Sending the large file took {time.time() - start_time} seconds")
    sender_ui = FileSenderUI(host, port)
    sender_ui.run()

 
