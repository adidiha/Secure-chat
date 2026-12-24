import socket
import threading
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
from Crypto.Cipher import AES


def user(c_sock, dico, list_info, list_names_):
    """sending RSA and receive AES"""
    key = RSA.generate(3072)
    decryptor = PKCS1_OAEP.new(key)
    c_sock.send(key.publickey().exportKey(format='PEM', passphrase=None, pkcs=1))
    d = c_sock.recv(4096)
    key1 = decryptor.decrypt(d)
    c_sock.send("ff".encode())
    d = c_sock.recv(4096)
    key2 = decryptor.decrypt(d)
    aes_key = AES.new(key1, AES.MODE_EAX, key2)
    c_sock.send(aes_key.encrypt("got".encode()))
    aes_key = AES.new(key1, AES.MODE_EAX, key2)
    User(aes_key, c_sock, dico, list_info, key1, key2, list_names_)


class User:
    def __init__(self, aes_key, c_sock, dico, list_info, key1, key2, list_names_):
        self.aes_key = aes_key
        self.c_sock = c_sock
        self.dico = dico
        self.list_information = list_info
        self.key1 = key1
        self.key2 = key2
        self.password = None
        self.username = None
        self.list_names_connected = []
        self.list_names = list_names_
        self.info = "no"
        self.connect()
        self.rsa_key = None
        self.msg = None

    def connect(self):
        """starting connection and handles old user"""
        d = self.c_sock.recv(4096)
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        user_typ = self.aes_key.decrypt(d).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        if user_typ == "new user":
            self.c_sock.send(self.aes_key.encrypt("got".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.new_user()
            self.startChat()
        elif user_typ == "bye":
            self.c_sock.send(self.aes_key.encrypt("bye".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.c_sock.close()
        else:
            if user_typ == "changing password":
                self.change()
            self.username = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.c_sock.send(self.aes_key.encrypt("got".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.password = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            check_answer = self.check()
            if check_answer == "not a correct password":
                self.c_sock.send(self.aes_key.encrypt("the password is wrong".encode()))
                self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
                self.connect()
            elif check_answer == "does not exists":
                self.c_sock.send(self.aes_key.encrypt("the username does not exists".encode()))
                self.connect()
            else:
                self.list_information[self.username] = self.c_sock
                self.c_sock.send(self.aes_key.encrypt("fine".encode()))
                self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)

        answer = False
        length = len(self.list_names)
        i = 0
        while i < length:
            if self.list_names[i] == self.username:
                answer = True
            i += 1

        if answer == False:
            self.list_names.append(self.username)

        if self.info == "bye":
            pass

        else:
            data = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            if data == "open":
                self.send_names()
            else:
                self.c_sock.close()

    def new_user(self):
        """handles new user"""
        self.username = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.c_sock.send(self.aes_key.encrypt("got".encode()))
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        self.password = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        check = self.check_if_exist()
        if check == "exist":
            self.c_sock.send(self.aes_key.encrypt("exist".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.new_user()
        else:
            self.c_sock.send(self.aes_key.encrypt("does not exist".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.dico[self.username] = self.password
            list_names.append(self.username)
            datta = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.list_information[self.username] = self.c_sock
            if datta == "open":
                self.send_names()
            else:
                self.c_sock.close()

    def check_if_exist(self):
        """check if the username exist"""
        for key in self.dico:
            if key == self.username:
                return "exist"
        return "does not exist"

    def change(self):
        """changing the password of the user"""
        name = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        if name == "bye":
            self.c_sock.close()
        else:
            self.c_sock.send(self.aes_key.encrypt("got".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.password = self.aes_key.decrypt(self.c_sock.recv(1024)).decode()
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.dico[name] = self.password
            self.c_sock.send(self.aes_key.encrypt("got".encode()))
            self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
            self.connect()

    def check(self):
        """check if the new user"""
        answer = "does not exists"
        for key in self.dico:
            if key == self.username:
                if self.dico[key] == self.password:
                    answer = "correct username and password"
                else:
                    answer = "not a correct password"
        return answer

    def send_names(self):
        """sending the names that are connected"""
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
        names = ','.join(self.list_names)
        d = self.aes_key.encrypt(names.encode())
        self.c_sock.send(d)
        self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)

        self.startChat()

    def accept_incoming_connections(self):
        """Sets up handling for incoming clients."""
        thread = threading.Thread(target=self.handeler, args=())
        thread.start()

    def startChat(self):
        """first connection with the client"""
        try:
            self.msg = self.c_sock.recv(1024)
            try:
                connected = self.msg.split("+".encode())
                if connected[0] == "reply".encode():
                    self.list_names_connected = connected[2].decode().split(",")
                    msg = "print+".encode() + connected[1] + "+".encode() + connected[3]
                    self.send_message(msg)

                elif connected[0] == "refresh".encode():
                    self.resend_names()

                else:
                    names = self.aes_key.decrypt(connected[0]).decode()
                    self.aes_key = AES.new(self.key1, AES.MODE_EAX, self.key2)
                    self.list_names_connected = names
                    if self.list_names_connected == "bye":
                        self.c_sock.close()
                    else:
                        names = connected[0]
                        self.list_names_connected = names
                        self.list_names_connected = self.list_names_connected.split(',')
                        names = names + "+".encode() + connected[1]
                        self.send_message(names.encode())
                        self.accept_incoming_connections()

            except:
                self.accept_incoming_connections()
        except:
            pass


    def handeler(self):
        """Handles receiving of messages"""
        while True:
            msg = self.c_sock.recv(1024)
            msg = msg.split("+".encode())
            if msg[0] == "bye".encode():
                self.info = "bye"
                self.c_sock.close()
                break
            elif msg[0] == "reply".encode():
                self.list_names_connected = msg[2].decode().split(",")
                msg = "print+".encode() + msg[1] + "+".encode() + msg[3]
                self.send_message(msg)
            elif msg[0] == "refresh".encode():
                self.resend_names()
            else:
                try:
                    self.send_message(msg[0])
                except:
                    break

    def send_message(self, msg):
        """sending the message to everyone that were chosen"""
        connected = ','.join(self.list_names_connected)
        for i in self.list_names_connected:
            client = self.list_information[i]
            client.send(msg + "+".encode() + connected.encode())
        self.handeler()

    def resend_names(self):
        """sending the names that are connected"""
        names = ','.join(self.list_names)
        self.c_sock.send("refresh+".encode() + names.encode())
        self.startChat()


if __name__ == '__main__':

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind(('0.0.0.0', 8001))
    server_socket.listen(5)

    data_from_c = " "
    list_information = {'mishel': "172.16.12.173", "adi": "172.16.15.194"}
    list_names = []
    dictionary = {"adi": "fgfg", "mishel": "fgfg"}

    while True:
        client_socket, address = server_socket.accept()

        t = threading.Thread(target=user, args=(client_socket, dictionary, list_information, list_names))
        t.start()

