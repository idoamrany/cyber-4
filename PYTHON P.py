"""
 HTTP Server Shell
 Author: Barak Gonen and Nir Dweck
 Purpose: Provide a basis for Ex. 4
 Note: The code is written in a simple way, without classes, log files or
 other utilities, for educational purpose
 Usage: Fill the missing functions and constants
"""

import socket
import os


QUEUE_SIZE = 10
IP = '0.0.0.0'
PORT = 8080
SOCKET_TIMEOUT = 2



WEB_ROOT = "./webroot"
DEFAULT_URL = "/index.html"

REDIRECTION_DICTIONARY = {
    "/moved": "/"
}

CONTENT_TYPES = {
    "html": "text/html; charset=utf-8",
    "jpg": "image/jpeg",
    "css": "text/css",
    "js": "text/javascript; charset=UTF-8",
    "txt": "text/plain",
    "ico": "image/x-icon",
    "gif": "image/jpeg",
    "png": "image/png"
}



def get_file_data(file_name):
    """
    Get data from file
    :param file_name: the name of the file
    :return: the file data in a string
    """

    with open(file_name, 'rb') as f:
        return f.read()

def handle_client_request(resource, client_socket):
    """
    Check the required resource, generate proper HTTP response and send
    to client
    :param resource: the required resource
    :param client_socket: a socket for the communication with the client
    :return: None
    """
    """ """
    if resource == '':
        uri = DEFAULT_URL
    else:
        uri = resource

    if uri == "/forbidden":
        header = "HTTP/1.1 403 Forbidden\r\n\r\n"
        body = b"<html><body><h1>403 Forbidden</h1></body></html>"
        client_socket.send(header.encode()+body)
        return


    if uri == "/error":
        header = "HTTP/1.1 500 Internal Server Error\r\n\r\n"
        body = b"<html><body><h1>500 Internal Server Error</h1></body></html>"
        client_socket.send(header.encode()+body)
        return

    if uri in REDIRECTION_DICTIONARY:
        header = (
            "HTTP/1.1 302 Temporarily Moved\r\n"
            "Location: /\r\n\r\n"
        )
        client_socket.send(header.encode())
        return


    if uri == "/":
        uri = DEFAULT_URL

    file_path = WEB_ROOT + uri

    if not os.path.isfile(file_path):
        header = "HTTP/1.1 404 Not Found\r\n\r\n"
        body = b"<html><body><h1>404 Not Found</h1></body></html>"
        client_socket.send(header.encode()+body)
        return

    file_type = file_path.split('.')[-1]
    content_type = CONTENT_TYPES.get(file_type, "application/octet-stream")

    data = get_file_data(file_path)

    http_header = (
        "HTTP/1.1 200 OK\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(data)}\r\n"
        "Connection: close\r\n\r\n"
    )

    http_response = http_header.encode() + data
    client_socket.send(http_response)


def validate_http_request(request):
    """
    Check if request is a valid HTTP request and returns TRUE / FALSE and
    the requested URL
    :param request: the request which was received from the client
    :return: a tuple of (True/False - depending if the request is valid,
    the requested resource )
    """

    try:
        request_line = request.splitlines()[0]
        parts = request_line.split(" ")
        if len(parts) != 3:
            return False, None

        method, resource, protocol = parts
        if method != 'GET' or not protocol.startswith('HTTP/') or not resource.startswith("/"):
            return False, None

        return True, resource

    except Exception:
        return False, None


def handle_client(client_socket):
    """
    Handles client requests: verifies client's requests are legal HTTP, calls
    function to handle the requests
    :param client_socket: the socket for the communication with the client
    :return: None
    """
    print('Client connected')
    while True:
        try:
            client_request = client_socket.recv(4096).decode()
            print(f"\n{client_request}\n")
            if not client_request:
                break
        except socket.timeout:
            print("Socket timeout, closing connection")
            break
        except Exception as e:
            print("Error receiving data:", e)
            break


        valid_http, resource = validate_http_request(client_request)
        if valid_http:
            print('Got a valid HTTP request')
            handle_client_request(resource, client_socket)
        else:
            header = "HTTP/1.1 400 Bad Request\r\n\r\n"
            body = b"<html><body><h1>400 Bad Request</h1></body></html>"
            client_socket.send(header.encode() + body)
            break
    print('Closing connection')


def main():
    while True:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            server_socket.bind((IP, PORT))
            server_socket.listen(QUEUE_SIZE)
            print("Listening for connections on port %d" % PORT)

            while True:
                client_socket, client_address = server_socket.accept()
                try:
                    print('New connection received')
                    client_socket.settimeout(SOCKET_TIMEOUT)
                    handle_client(client_socket)
                except socket.error as err:
                    print('received socket exception - ' + str(err))
                finally:
                    client_socket.close()
        except socket.error as err:
            print('received socket exception - ' + str(err))
        finally:
            server_socket.close()


if __name__ == "__main__":
    # Call the main handler function
    main()