"""
Redis Protocol (RESP) Handler
Handles serialization (Python → bytes) and deserialization (bytes → Python)
"""

class ProtocolHandler:
    def __init__(self):
        pass
    
    # ============ WRITING (Serialization) ============
    # Convert Python objects to Redis protocol format
    
    def write(self, obj):
        """
        Main entry point for serialization.
        Takes a Python object and returns bytes in RESP format.
        """
        if isinstance(obj, bytes):
            return self._write_bulk_string(obj)
        elif isinstance(obj, str):
            # Check if it's an error message
            if obj.startswith("ERROR:") or obj.startswith("ERR"):
                return self._write_error(obj)
            return self._write_bulk_string(obj.encode('utf-8'))
        elif isinstance(obj, int):
            return self._write_integer(obj)
        elif isinstance(obj, list):
            return self._write_array(obj)
        elif obj is None:
            return self._write_null()
        else:
            raise ValueError(f"Unsupported type: {type(obj)}")
    
    def _write_bulk_string(self, data: bytes) -> bytes:
        """
        Bulk String: ${length}\r\n{data}\r\n
        Example: $5\r\nhello\r\n
        """
        # TODO: Implement this!
        # Hint: return f"${len(data)}\r\n{data}\r\n".encode()
        length_header = f"${len(data)}\r\n".encode()
        return length_header + data + b"\r\n" 
    
    def _write_integer(self, num: int) -> bytes:
        """
        Integer: :{number}\r\n
        Example: :42\r\n
        """
        # TODO: Implement this!
        return f":{num}\r\n".encode()
    
    def _write_array(self, items: list) -> bytes:
        """
        Array: *{count}\r\n{elements}
        Example: *2\r\n$3\r\nfoo\r\n$3\r\nbar\r\n
        """
        result = f"*{len(items)}\r\n".encode()

        for item in items:
            result += self.write(item)

        return result
    
    def _write_null(self) -> bytes:
        """
        Null: $-1\r\n
        """
        # TODO: Implement this!
        return "$-1\r\n".encode()
    
    def _write_simple_string(self, s: str) -> bytes:
        """
        Simple String: +{string}\r\n
        Example: +OK\r\n
        """
        # TODO: Implement this!
        return f"{s}\r\n"
    
    def _write_error(self, msg: str) -> bytes:
        """
        Error: -{message}\r\n
        Example: -ERR unknown command\r\n
        """
        return f"-{msg}\r\n".encode()
    
    
    # ============ READING (Deserialization) ============
    # Convert bytes from Redis protocol format to Python objects
    
    def read(self, socket_file):
        """
        Main entry point for deserialization.
        Reads from a file-like socket and returns a Python object.
        
        socket_file: A file-like object (from socket.makefile('rb'))
        """
        # Read the first byte to determine the type
        first_byte = socket_file.read(1)
        
        if not first_byte:
            return None  # Connection closed
        
        # Decode the type prefix
        type_prefix = first_byte.decode('utf-8')
        
        # Dispatch to the appropriate handler
        if type_prefix == '+':
            return self._read_simple_string(socket_file)
        elif type_prefix == '-':
            return self._read_error(socket_file)
        elif type_prefix == ':':
            return self._read_integer(socket_file)
        elif type_prefix == '$':
            return self._read_bulk_string(socket_file)
        elif type_prefix == '*':
            return self._read_array(socket_file)
        else:
            raise ValueError(f"Unknown type prefix: {type_prefix}")
    
    def _read_line(self, socket_file):
        """
        Helper: Read a line until \r\n
        Returns the line WITHOUT \r\n
        """
        line = b''
        while True:
            byte = socket_file.read(1)
            if not byte:
                raise EOFError("Connection closed while reading line")
            if byte == b'\r':
                # Next byte should be \n
                next_byte = socket_file.read(1)
                if next_byte == b'\n':
                    break
                else:
                    line += byte + next_byte
            else:
                line += byte
        return line.decode('utf-8')
    
    def _read_simple_string(self, socket_file):
        """
        Simple String: +{string}\r\n
        We already read the '+', now read until \r\n
        """
        return self._read_line(socket_file)
    
    def _read_error(self, socket_file):
        """
        Error: -{message}\r\n
        We already read the '-', now read the message
        """
        msg = self._read_line(socket_file)
        return Exception(msg)  # Return as exception
    
    def _read_integer(self, socket_file):
        """
        Integer: :{number}\r\n
        We already read the ':', now read the number
        """
        # TODO: Implement this!
        # Hint: Read the line, convert to int
        line = self._read_line(socket_file)
        return int(line)
    
    def _read_bulk_string(self, socket_file):
        """
        Bulk String: ${length}\r\n{data}\r\n
        We already read the '$', now read length and data
        """
        # TODO: Implement this!
        # Hint 1: Read the length line
        # Hint 2: If length is -1, return None (NULL)
        # Hint 3: Read exactly 'length' bytes
        # Hint 4: Read the trailing \r\n
        length_str = self._read_line(socket_file)
        length = int(length_str)

        if length == -1:
            return None 
        
        data = socket_file.read(length)

        socket_file.read(2)

        return data 
    
    def _read_array(self, socket_file):
        """
        Array: *{count}\r\n{elements}
        We already read the '*', now read count and elements
        """
        # TODO: Implement this!
        # Hint 1: Read the count
        # Hint 2: Loop 'count' times
        # Hint 3: Call self.read() recursively for each element
        count_str = self._read_line(socket_file)
        count = int(count_str)

        result = []

        for _ in range(count):
            element = self.read(socket_file)
            result.append(element)

        return result

# ============ Testing Code ============
if __name__ == "__main__":
    protocol = ProtocolHandler()
    
    # Test 1: Bulk String
    result = protocol.write("hello")
    print("Test 1 - Bulk String:")
    print(f"Input: 'hello'")
    print(f"Output: {result}")
    print(f"Expected: b'$5\\r\\nhello\\r\\n'")
    print()
    
    # Test 2: Integer
    result = protocol.write(42)
    print("Test 2 - Integer:")
    print(f"Input: 42")
    print(f"Output: {result}")
    print(f"Expected: b':42\\r\\n'")
    print()
    
    # Test 3: Array
    result = protocol.write(["GET", "mykey"])
    print("Test 3 - Array:")
    print(f"Input: ['GET', 'mykey']")
    print(f"Output: {result}")
    print(f"Expected: b'*2\\r\\n$3\\r\\nGET\\r\\n$5\\r\\nmykey\\r\\n'")
    print()
    
    print("=" * 50)
    print("READING TESTS")
    print("=" * 50)
    print()
    
    # For reading, we need to simulate a socket file
    from io import BytesIO
    
    # Test 4: Read Integer
    data = b':42\r\n'
    socket_file = BytesIO(data)
    result = protocol.read(socket_file)
    print("Test 4 - Read Integer:")
    print(f"Input bytes: {data}")
    print(f"Output: {result}")
    print(f"Expected: 42")
    print()
    
    # Test 5: Read Bulk String
    data = b'$5\r\nhello\r\n'
    socket_file = BytesIO(data)
    result = protocol.read(socket_file)
    print("Test 5 - Read Bulk String:")
    print(f"Input bytes: {data}")
    print(f"Output: {result}")
    print(f"Expected: b'hello'")
    print()
    
    # Test 6: Read Array
    data = b'*4\r\n$3\r\nGET\r\n$5\r\nmykey\r\n$3\r\nGET\r\n$5\r\nmykey\r\n'
    socket_file = BytesIO(data)
    result = protocol.read(socket_file)
    print("Test 6 - Read Array:")
    print(f"Input bytes: {data}")
    print(f"Output: {result}")
    print(f"Expected: [b'GET', b'mykey']")
    print()
    
    # Test 7: Read NULL
    data = b'$-1\r\n'
    socket_file = BytesIO(data)
    result = protocol.read(socket_file)
    print("Test 7 - Read NULL:")
    print(f"Input bytes: {data}")
    print(f"Output: {result}")
    print(f"Expected: None")
    print()
