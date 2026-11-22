from PIL import Image

import socket, re

IAC, WILL = 255, 251
ECHO, SGA = 1, 3

def clean(data):

    data = re.sub(rb"\xff[\xfb-\xfe].", b"", data)
    data = re.sub(rb"\xff\xfa.*?\xff\xf0", b"", data, flags=re.S)

    return data.decode(errors="ignore")


def border_display(connection, results):
    connection.send(f"\x1b[?7l".encode("utf-8")) # to make it so cursor doesnt just stay on the last line
    connection.send(f"\x1b[?25l".encode("utf-8")) # to remove cursor
    connection.send(f"\x1b[38;2;251;255;0m".encode("utf-8")) # for the yellow colour

    # connection.send(f"\x1b[2t".encode("utf-8")) ## 2 - minimizes window, 1 - resets the window

    y = 0
    for i in range(1, int(results[2])+1):
        connection.send(f"\x1b[0;{i}H█".encode('utf-8'))
        y += 1

    y = 0

    for i in range(1, int(results[2])+1):
        connection.send(f"\x1b[{results[1]};{i}H█".encode('utf-8'))
        y += 1

    y = 0

    for i in range(1, int(results[1])+1):
        connection.send(f"\x1b[{i};0H█".encode("utf-8"))
        y += 1

    y = 0

    for i in range(1, int(results[1])+1):
        connection.send(f"\x1b[{i};{results[2]}H█".encode("utf-8"))
        y+= 1

    for i in range(5):
        connection.send(f"\x1b[17;{50+i}H─".encode("utf-8"))

    for i in range(5):
            connection.send(f"\x1b[19;{50+i}H─".encode("utf-8"))

def button_display(connection, Hover=None, Clicked=None):
    if Hover == None:
        connection.send(f"\x1b[38;2;251;255;0m".encode("utf-8"))
    else:
        print("hi")
        connection.send(f"\x1b[38;2;255;0;0m".encode("utf-8"))

    if Clicked == True:
        connection.send(f"\x1b[38;2;0;255;0m".encode("utf-8"))

    connection.send(f"\x1b[17;51H{'─' * 4}".encode("utf-8"))

    connection.send(f"\x1b[19;51H{'─' * 4}".encode("utf-8"))

    connection.send(f"\x1b[17;50H┌".encode("utf-8"))

    connection.send(f"\x1b[17;55H┐".encode("utf-8"))

    connection.send(f"\x1b[19;50H└".encode("utf-8"))

    connection.send(f"\x1b[19;55H┘".encode("utf-8"))
    
    connection.send(f"\x1b[18;50H│".encode("utf-8"))
    connection.send(f"\x1b[18;55H│".encode("utf-8"))

s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
s.bind(("127.0.0.1", 444))
s.listen()

while True:
    connection, address = s.accept()
    connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    print(address)
    connection.send(bytes([IAC, WILL, ECHO, IAC, WILL, SGA]))  # character mode
    connection.send(b"\x1b[8;35;100t hi\r\n")
    connection.send(b"\x1b[18t \r\n")
    connection.send(b"\x1b[?1003h\x1b[?1006h")
    hover = False

    while True:

        data = connection.recv(1024)
        if not data:
            break
        decode = repr(clean(data)).replace("'\\x1b[", "")
        for i in "t'":
            decode = decode.replace(i, '')
        results = decode.split(";")
        print(results)
        if len(results) <= 1:
            print(data)
            continue
        elif results[0].startswith("<"):
            stripped = results[2].strip("Mm")
            stripped_event = results[0].strip("<")
            if int(stripped_event) == 35:
                if int(results[1]) in range(50, 55) and int(stripped) in range(17, 20): 
                    if hover == True:
                        pass
                    else:
                        button_display(connection, True)
                        hover = True
                else:
                    if hover == False:
                        pass
                    else:
                        button_display(connection)
                        hover = False
            elif int(stripped_event) == 0:
                if "m" in results[2]:
                    print("fart")
                    button_display(connection, True)
                elif int(results[1]) in range(50, 55) and int(stripped) in range(17, 20):
                    button_display(connection, Clicked=True)

            continue

        border_display(connection, results)
        button_display(connection)