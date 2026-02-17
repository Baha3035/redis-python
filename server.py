"""
Redis-like Server
A simple in-memory key-value store using the Redis protocol (RESP)
"""
import socket
import threading
from protocol import ProtocolHandler

HOST = '127.0.0.1'
PORT = 9000

# Global in-memory storage
storage = {}

def handle_client(conn, addr):
    """Handle a single client connection"""
    protocol = ProtocolHandler()
    
    with conn:
        print(f"[INFO] Client connected: {addr}")
        socket_file = conn.makefile('rwb')
        
        while True:
            try:
                # Read command from client
                data = protocol.read(socket_file)
                
                if not data:
                    print(f"[INFO] Client disconnected: {addr}")
                    break
                
                # Process command
                response = process_command(data, protocol)
                
                # Send response
                socket_file.write(response)
                socket_file.flush()
                
            except EOFError:
                print(f"[INFO] Connection closed by client: {addr}")
                break
            except Exception as e:
                print(f"[ERROR] Error handling client {addr}: {e}")
                error_response = protocol.write(f"ERROR: {str(e)}")
                try:
                    socket_file.write(error_response)
                    socket_file.flush()
                except:
                    break

def process_command(data, protocol):
    """Process a command and return the response bytes"""
    try:
        # Validate command format
        if not isinstance(data, list) or len(data) == 0:
            return protocol.write("ERROR: Invalid command format")
        
        # Extract command and convert to uppercase
        command = data[0].decode('utf-8').upper()
        
        # Route to appropriate handler
        if command == 'GET':
            return handle_get(data, protocol)
        elif command == 'SET':
            return handle_set(data, protocol)
        elif command == 'DELETE' or command == 'DEL':
            return handle_delete(data, protocol)
        elif command == 'FLUSH':
            return handle_flush(data, protocol)
        elif command == 'MGET':
            return handle_mget(data, protocol)
        elif command == 'MSET':
            return handle_mset(data, protocol)
        else:
            return protocol.write(f"ERROR: Unknown command '{command}'")
    
    except Exception as e:
        return protocol.write(f"ERROR: {str(e)}")

def handle_get(data, protocol):
    """GET key - Retrieve value for a key"""
    if len(data) < 2:
        return protocol.write("ERROR: GET requires a key")
    
    key = data[1]
    value = storage.get(key)
    return protocol.write(value)

def handle_set(data, protocol):
    """SET key value - Store a key-value pair"""
    if len(data) < 3:
        return protocol.write("ERROR: SET requires key and value")
    
    key = data[1]
    value = data[2]
    storage[key] = value
    return protocol.write("OK")

def handle_delete(data, protocol):
    """DELETE key - Remove a key, returns 1 if deleted, 0 if not found"""
    if len(data) < 2:
        return protocol.write("ERROR: DELETE requires a key")
    
    key = data[1]
    if key in storage:
        del storage[key]
        return protocol.write(1)
    else:
        return protocol.write(0)

def handle_flush(data, protocol):
    """FLUSH - Clear all keys, returns number of keys deleted"""
    count = len(storage)
    storage.clear()
    return protocol.write(count)

def handle_mget(data, protocol):
    """MGET key1 key2 ... - Get multiple keys, returns array of values"""
    if len(data) < 2:
        return protocol.write("ERROR: MGET requires at least one key")
    
    keys = data[1:]
    values = [storage.get(key) for key in keys]
    return protocol.write(values)

def handle_mset(data, protocol):
    """MSET key1 val1 key2 val2 ... - Set multiple key-value pairs"""
    if len(data) < 3:
        return protocol.write("ERROR: MSET requires at least one key-value pair")
    
    # Check if we have pairs (odd number means incomplete pair)
    args = data[1:]
    if len(args) % 2 != 0:
        return protocol.write("ERROR: MSET requires pairs of keys and values")
    
    # Set all key-value pairs
    for i in range(0, len(args), 2):
        key = args[i]
        value = args[i + 1]
        storage[key] = value
    
    return protocol.write("OK")

def start_server(host=HOST, port=PORT):
    """Start the Redis-like server"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen()
        
        print(f"[INFO] Redis-like server started on {host}:{port}")
        print(f"[INFO] Waiting for connections...")
        
        while True:
            try:
                conn, addr = server_socket.accept()
                thread = threading.Thread(target=handle_client, args=(conn, addr))
                thread.daemon = True
                thread.start()
            except KeyboardInterrupt:
                print("\n[INFO] Server shutting down...")
                break
            except Exception as e:
                print(f"[ERROR] Error accepting connection: {e}")

if __name__ == "__main__":
    start_server()
