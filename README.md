# Redis-Like Server in Python

A learning project implementing a simplified Redis-like in-memory key-value store with the Redis Serialization Protocol (RESP).

## 🎓 Purpose

This project is built for learning and understanding:
- Socket programming in Python
- Network protocols and serialization
- Multi-threaded server architecture
- Redis protocol (RESP) implementation

**Status**: 🚧 Work in progress - actively adding features and improvements

## 🌟 Features

- **Concurrent connections** using threading
- **Redis protocol (RESP)** for client-server communication
- **In-memory key-value storage**
- **Supported commands**:
  - `GET key` - Retrieve value for a key
  - `SET key value` - Store a key-value pair
  - `DELETE key` - Remove a key
  - `FLUSH` - Clear all keys
  - `MGET key1 key2 ...` - Get multiple keys
  - `MSET key1 val1 key2 val2 ...` - Set multiple key-value pairs

## 🏃 Quick Start

### Start the server:
```bash
python3 server.py
```

Server will listen on `127.0.0.1:9000`

### Use the client:
```python
from protocol_client import RedisClient

client = RedisClient()

# Set a value
client.set('mykey', 'myvalue')

# Get a value
result = client.get('mykey')
print(result)  # b'myvalue'

# Delete a key
client.delete('mykey')

# Close connection
client.close()
```

## 📁 Project Structure

```
.
├── server.py           # Main server implementation
├── protocol.py         # Redis protocol (RESP) handler
├── protocol_client.py  # Client library
└── README.md          # This file
```

## 🧪 Running Tests

```bash
python3 protocol_client.py
```

## 🔧 Technical Details

- **Protocol**: Redis Serialization Protocol (RESP)
- **Concurrency**: Multi-threaded (one thread per client)
- **Storage**: In-memory dictionary
- **Language**: Python 3.x

## 📚 Inspiration

This project is inspired by the excellent tutorial:
[Building a Simple Redis Server with Python](https://charlesleifer.com/blog/building-a-simple-redis-server-with-python/) by Charles Leifer

## 🎯 Roadmap

- [x] Basic server with socket handling
- [x] Threading for concurrent connections
- [x] Redis protocol implementation
- [x] Core commands (GET, SET)
- [x] Extended commands (DELETE, FLUSH, MGET, MSET)
- [x] Error handling
- [ ] Persistence (save to disk)
- [ ] More data types (lists, sets, hashes)
- [ ] Pub/Sub support
- [ ] TTL (time-to-live) for keys
- [ ] Benchmarking and performance testing

## 📝 License

MIT License - feel free to use for learning!

## 🤝 Contributing

This is a personal learning project, but feedback and suggestions are welcome!
