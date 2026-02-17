"""
Redis Protocol Client
A client library for connecting to the Redis-like server
"""
import socket
from protocol import ProtocolHandler

HOST = '127.0.0.1'
PORT = 9000

class RedisClient:
    """Client for Redis-like server using RESP protocol"""
    
    def __init__(self, host=HOST, port=PORT):
        self.protocol = ProtocolHandler()
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.connect((host, port))
        self.socket_file = self.socket.makefile('rwb')
    
    def execute(self, *args):
        """
        Execute a command by sending it as an array.
        
        Args:
            *args: Command and arguments
            
        Returns:
            Response from server
            
        Example:
            client.execute('SET', 'mykey', 'myvalue')
        """
        # Convert args to list of strings
        command = [str(arg) for arg in args]
        
        # Encode using protocol
        request_bytes = self.protocol.write(command)
        
        # Send request
        self.socket_file.write(request_bytes)
        self.socket_file.flush()
        
        # Read response
        response = self.protocol.read(self.socket_file)
        
        # If response is an Exception, raise it
        if isinstance(response, Exception):
            raise response
        
        return response
    
    def get(self, key):
        """
        GET key - Retrieve value for a key
        
        Returns:
            Value as bytes, or None if key doesn't exist
        """
        return self.execute('GET', key)
    
    def set(self, key, value):
        """
        SET key value - Store a key-value pair
        
        Returns:
            b'OK' on success
        """
        return self.execute('SET', key, value)
    
    def delete(self, key):
        """
        DELETE key - Remove a key
        
        Returns:
            1 if deleted, 0 if key didn't exist
        """
        return self.execute('DELETE', key)
    
    def flush(self):
        """
        FLUSH - Clear all keys
        
        Returns:
            Number of keys deleted
        """
        return self.execute('FLUSH')
    
    def mget(self, *keys):
        """
        MGET key1 key2 ... - Get multiple keys
        
        Returns:
            List of values (None for missing keys)
        """
        return self.execute('MGET', *keys)
    
    def mset(self, *items):
        """
        MSET key1 val1 key2 val2 ... - Set multiple key-value pairs
        
        Args:
            *items: Alternating keys and values
            
        Returns:
            b'OK' on success
            
        Example:
            client.mset('key1', 'val1', 'key2', 'val2')
        """
        if len(items) % 2 != 0:
            raise ValueError("MSET requires pairs of keys and values")
        return self.execute('MSET', *items)
    
    def close(self):
        """Close the connection"""
        self.socket_file.close()
        self.socket.close()


if __name__ == "__main__":
    # Comprehensive test suite
    print("=" * 60)
    print("Redis-like Server Client Test Suite")
    print("=" * 60)
    print()
    
    client = RedisClient()
    
    # Test 1: Basic SET and GET
    print("Test 1: Basic SET and GET")
    client.set('mykey', 'myvalue')
    result = client.get('mykey')
    print(f"  SET mykey myvalue -> {result}")
    assert result == b'myvalue', "GET should return the set value"
    print("  ✓ Passed")
    print()
    
    # Test 2: GET non-existent key
    print("Test 2: GET non-existent key")
    result = client.get('nonexistent')
    print(f"  GET nonexistent -> {result}")
    assert result is None, "GET should return None for missing keys"
    print("  ✓ Passed")
    print()
    
    # Test 3: DELETE
    print("Test 3: DELETE")
    client.set('temp', 'value')
    result = client.delete('temp')
    print(f"  DELETE temp (exists) -> {result}")
    assert result == 1, "DELETE should return 1 for existing key"
    
    result = client.delete('temp')
    print(f"  DELETE temp (not exists) -> {result}")
    assert result == 0, "DELETE should return 0 for non-existing key"
    print("  ✓ Passed")
    print()
    
    # Test 4: MSET and MGET
    print("Test 4: MSET and MGET")
    client.mset('key1', 'val1', 'key2', 'val2', 'key3', 'val3')
    result = client.mget('key1', 'key2', 'key3')
    print(f"  MGET key1 key2 key3 -> {result}")
    assert result == [b'val1', b'val2', b'val3'], "MGET should return all values"
    print("  ✓ Passed")
    print()
    
    # Test 5: MGET with missing keys
    print("Test 5: MGET with missing keys")
    result = client.mget('key1', 'missing', 'key3')
    print(f"  MGET key1 missing key3 -> {result}")
    assert result == [b'val1', None, b'val3'], "MGET should return None for missing keys"
    print("  ✓ Passed")
    print()
    
    # Test 6: Values with spaces
    print("Test 6: Values with spaces")
    client.set('name', 'John Smith')
    result = client.get('name')
    print(f"  GET name -> {result}")
    assert result == b'John Smith', "Should handle values with spaces"
    print("  ✓ Passed")
    print()
    
    # Test 7: FLUSH
    print("Test 7: FLUSH")
    count = client.flush()
    print(f"  FLUSH -> {count} keys deleted")
    result = client.get('key1')
    print(f"  GET key1 (after flush) -> {result}")
    assert result is None, "All keys should be deleted after FLUSH"
    print("  ✓ Passed")
    print()
    
    # Test 8: Error handling
    print("Test 8: Error handling")
    try:
        client.execute('INVALID_COMMAND')
        print("  ✗ Failed - should have raised exception")
    except Exception as e:
        print(f"  Caught expected error: {e}")
        print("  ✓ Passed")
    print()
    
    # Close connection
    client.close()
    
    print("=" * 60)
    print("All tests passed! ✓")
    print("=" * 60)
