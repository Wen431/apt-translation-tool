import socket

def find_free_port():
    for port in [9000, 9001, 9002, 9090, 8080, 5000, 6000, 7000, 7001]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            result = s.connect_ex(('localhost', port))
            s.close()
            if result != 0:
                print(f"Port {port}: FREE")
            else:
                print(f"Port {port}: IN USE")
        except:
            print(f"Port {port}: FREE")

if __name__ == "__main__":
    find_free_port()
