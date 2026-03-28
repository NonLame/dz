import socket
import datetime

def parse_request(request_data):
    lines = request_data.split('\r\n')
    if not lines:
        return None
    
    first_line = lines[0]
    parts = first_line.split()
    
    if len(parts) >= 2:
        return parts[1]
    return None

def create_response(status_code, content, content_type="text/html; charset=utf-8", headers=None):
    status_messages = {
        200: "OK",
        302: "Found",
        404: "Not Found"
    }
    
    response = f"HTTP/1.1 {status_code} {status_messages.get(status_code, 'Unknown')}\r\n"
    response += f"Content-Type: {content_type}\r\n"
    response += f"Content-Length: {len(content.encode('utf-8'))}\r\n"
    
    if headers:
        for header, value in headers.items():
            response += f"{header}: {value}\r\n"
    
    response += f"Date: {datetime.datetime.now().strftime('%a, %d %b %Y %H:%M:%S GMT')}\r\n"
    response += f"Connection: close\r\n\r\n"
    response += content
    
    return response

def handle_request(path):
    if path == "/":
        html = "<!DOCTYPE html><html><head><title>Главная</title></head><body><h1>Hello, Web!</h1><p><a href='/about'>Обо мне</a> | <a href='/google'>Перейти в Google</a></p></body></html>"
        return create_response(200, html)
    
    elif path == "/about":
        html = """<!DOCTYPE html>
<html>
<head><title>Обо мне</title></head>
<body>
    <h1>Обо мне</h1>
    <p>ильяяя</p>
    <p><a href='/'>На главную</a></p>
</body>
</html>"""
        return create_response(200, html)
    
    elif path == "/google":
        headers = {"Location": "https://google.com"}
        html = "<html><body><h1>Перенаправление...</h1><p>Вы будете перенаправлены на Google.</p></body></html>"
        return create_response(302, html, headers=headers)
    
    else:
        html = f"""<!DOCTYPE html>
<html>
<head><title>404 Not Found</title></head>
<body>
    <h1>404 Not Found</h1>
    <p>Запрашиваемая страница {path} не найдена на сервере.</p>
    <p><a href='/'>Вернуться на главную</a></p>
</body>
</html>"""
        return create_response(404, html)

def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    host = 'localhost'
    port = 8080
    
    server_socket.bind((host, port))
    server_socket.listen(5)
    
    print(f"Сервер запущен на http://{host}:{port}")
    print("Ожидание подключений...")
    
    try:
        while True:
            client_socket, client_address = server_socket.accept()
            print(f"Подключен клиент: {client_address}")
            
            request_data = client_socket.recv(4096).decode('utf-8')
            
            if request_data:
                print(f"Получен запрос:\n{request_data[:500]}...\n")
                
                path = parse_request(request_data)
                print(f"Запрошен путь: {path}")
                
                response = handle_request(path) if path else handle_request("/")
                
                client_socket.sendall(response.encode('utf-8'))
                print(f"Отправлен ответ для пути: {path}")
            
            client_socket.close()
            print(f"Соединение с {client_address} закрыто\n")
            
    except KeyboardInterrupt:
        print("\nСервер останавливается...")
    finally:
        server_socket.close()
        print("Сервер остановлен")

if __name__ == "__main__":
    main()